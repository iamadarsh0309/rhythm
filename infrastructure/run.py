"""Local-only launcher. Keep verification data separate from the demo."""

import argparse
import os
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".local"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def run(*args, cwd=ROOT):
    subprocess.run(args, cwd=cwd, check=True)


def django(*args):
    return [sys.executable, "manage.py", *args]


def manage(*args):
    run(*django(*args), cwd=ROOT / "backend")


def web_env():
    """The web app and HTTP tests don't need Django or database configuration."""
    return {
        key: value
        for key, value in os.environ.items()
        if key
        in {
            "PATH",
            "HOME",
            "LANG",
            "TMPDIR",
            "CI",
            "CHROME_PATH",
            "BASE_URL",
            "CRM2_API_PORT",
            "PLAYWRIGHT_BROWSERS_PATH",
        }
    }


@contextmanager
def database(directory, mode):
    """Run a private PostgreSQL instance with only a local, owner-only socket."""
    os.environ.pop("CRM2_SQLITE_PATH", None)
    if mode == "compose":
        if not os.getenv("PGPASSWORD") or os.getenv("PGHOST", "127.0.0.1") != "127.0.0.1":
            raise SystemExit("Compose requires PGPASSWORD and a loopback database")
        yield
        return
    if mode == "sqlite":
        print("Local database: SQLite", flush=True)
        os.environ["CRM2_SQLITE_PATH"] = str(directory / "crm2.sqlite3")
        yield
        return
    print("Local database: private PostgreSQL", flush=True)
    pgdata = directory / "postgres"
    if not (pgdata / "PG_VERSION").exists():
        run(
            "initdb",
            "-D",
            pgdata,
            "-U",
            "crm2",
            "--encoding=UTF8",
            "--locale=C",
            "--auth-local=trust",
            "--auth-host=reject",
            "--no-instructions",
        )
    with tempfile.TemporaryDirectory(prefix="socket-", dir=directory) as socket_dir:
        if len(os.fsencode(socket_dir)) > 85:
            raise SystemExit("Path too long for a PostgreSQL socket. Use CRM2_DB=sqlite.")
        os.environ.update(PGHOST=socket_dir, PGPORT="55432", PGUSER="crm2", PGDATABASE="postgres")
        # pg_ctl parses -o with a shell. Use a relative path from PGDATA for the socket.
        sock = Path(socket_dir).name
        options = (
            f"-k ../{sock} -p 55432 -c listen_addresses='' "
            "-c shared_buffers=16MB -c max_connections=20"
        )
        ctl = ["pg_ctl", "-D", pgdata]
        run(*ctl, "-l", directory / "postgres.log", "-o", options, "-w", "start")
        try:
            yield
        finally:
            run(*ctl, "-m", "fast", "-w", "stop")


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@contextmanager
def service(command, directory, url, *, env=None):
    proc = subprocess.Popen(command, cwd=ROOT / directory, env=env)
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise SystemExit(f"{directory} exited during startup")
            try:
                with urlopen(url, timeout=1) as response:
                    if response.status == 200:
                        break
            except (URLError, TimeoutError):
                time.sleep(0.1)
        else:
            raise SystemExit(f"Service did not start: {url}")
        yield proc
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def serve(verify):
    api = free_port() if verify else int(os.getenv("CRM2_API_PORT", "8000"))
    os.environ["CRM2_API_PORT"] = str(api)
    with ExitStack() as stack:
        backend = stack.enter_context(
            service(
                django("runserver", f"127.0.0.1:{api}", "--noreload"),
                "backend",
                f"http://127.0.0.1:{api}/api/v1/health/",
            )
        )
        port = free_port() if verify else int(os.getenv("CRM2_WEB_PORT", "5173"))
        url = f"http://127.0.0.1:{port}"
        vite = ["node_modules/.bin/vite"]
        if verify:
            vite.append("preview")
        frontend = stack.enter_context(
            service([*vite, "--port", str(port)], "frontend", url, env=web_env())
        )
        if verify:
            os.environ["BASE_URL"] = url
            if CHROME.exists():
                os.environ.setdefault("CHROME_PATH", str(CHROME))
            subprocess.run(
                ["node_modules/.bin/playwright", "test"],
                cwd=ROOT / "testing",
                env=web_env(),
                check=True,
            )
            if shutil.which("ps"):
                rss = subprocess.check_output(["ps", "-o", "rss=", "-p", str(backend.pid)])
                print(f"API resident memory after tests: {int(rss) / 1024:.1f} MiB")
        else:
            print(f"CRM2: {url} (Ctrl+C stops all local services)", flush=True)
            while backend.poll() is None and frontend.poll() is None:
                time.sleep(1)
            raise SystemExit("A local service stopped")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=["dev", "verify", "test", "migrate", "seed", "makemigrations"]
    )
    action = parser.parse_args().action
    local_pg = all(shutil.which(tool) for tool in ("initdb", "pg_ctl")) and os.getuid() != 0
    mode = os.getenv("CRM2_DB", "postgres" if local_pg else "sqlite")
    if mode not in {"compose", "postgres", "sqlite"}:
        raise SystemExit("CRM2_DB must be postgres, compose or sqlite")
    LOCAL.mkdir(mode=0o700, exist_ok=True)
    os.environ.update(CRM2_DEMO="1", CRM2_SECRET_KEY=secrets.token_urlsafe(48))
    with ExitStack() as stack:
        directory = LOCAL
        if action in {"verify", "test"}:
            directory = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=LOCAL)))
            if mode == "compose":
                mode = "postgres" if local_pg else "sqlite"
        stack.enter_context(database(directory, mode))
        if action == "makemigrations":
            manage(
                "makemigrations",
                "users",
                "workspaces",
                "subscriptions",
                "leads",
                "usage",
            )
            return
        if action in {"verify", "test"}:
            manage("makemigrations", "--check", "--dry-run")
            manage("test")
            if action == "test":
                return
        manage("migrate", "--noinput")
        if action != "migrate":
            manage("seed_demo")
        if action in {"dev", "verify"}:
            serve(action == "verify")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        main()
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
