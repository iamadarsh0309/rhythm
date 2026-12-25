"""Check the *resolved* OpenCode profiles before dispatching the CRM2 workers."""

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKERS = {
    "frontend": {"src/*", "public/*", "index.html"},
    "backend": {"apps/*", "services/*", "config/*"},
    "testing": {
        "api/*",
        "e2e/*",
        "contracts/*",
        "fixtures/*",
        "security/*",
        "performance/*",
        "playwright.config.ts",
    },
}


def lookup(endpoint):
    output = subprocess.check_output(
        [
            "opencode",
            "api",
            "get",
            f"/api/{endpoint}",
            "-H",
            f"x-opencode-directory:{ROOT}",
        ],
        cwd=ROOT,
    )
    result = json.loads(output)
    if Path(result["location"]["directory"]).resolve() != ROOT:
        raise SystemExit("OpenCode is using the wrong project location")
    return {item["id"]: item for item in result["data"]}


def verify_agent(profile, reset, permitted):
    rules = profile["permissions"]
    boundary = {"action": reset, "resource": "*", "effect": "deny"}
    if boundary not in rules:
        raise SystemExit(f"{profile['id']}: no default deny for {reset}")
    effective = rules[len(rules) - rules[::-1].index(boundary) :]
    actual = {(r["action"], r["resource"]) for r in effective if r["effect"] != "deny"}
    if actual != permitted:
        raise SystemExit(f"{profile['id']}: unexpected permissions: {actual ^ permitted}")


def main():
    agents = lookup("agent")
    skills = lookup("skill")
    if agents["cto"]["mode"] != "primary":
        raise SystemExit("CTO must be primary")
    verify_agent(agents["cto"], "subagent", {("subagent", name) for name in WORKERS})
    for name, paths in WORKERS.items():
        if agents[name]["mode"] != "subagent" or f"crm-{name}" not in skills:
            raise SystemExit(f"{name}: missing specialist or skill")
        verify_agent(
            agents[name],
            "*",
            {
                ("read", name),
                ("read", f"{name}/*"),
                ("skill", f"crm-{name}"),
                *(("edit", f"{name}/{path}") for path in paths),
            },
        )
        folder = ROOT / name
        if folder.is_symlink() or not folder.is_dir():
            raise SystemExit(f"Missing or linked workspace: {folder}")
        for base, dirs, files in os.walk(folder):
            for child in dirs + files:
                entry = Path(base) / child
                if entry.is_symlink() and not entry.resolve().is_relative_to(folder):
                    raise SystemExit(f"External symlink: {entry}")
            # These dependency directories are denied to workers.
            dirs[:] = [d for d in dirs if d not in {".venv", "node_modules"}]
        print(f"{name}: default deny, scoped source edits, no shell, search or delegation")


if __name__ == "__main__":
    main()
