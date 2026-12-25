"""Conservative budget: sum all JavaScript chunks, including lazy imports."""

import gzip
from pathlib import Path

assets = Path(__file__).resolve().parents[1] / "frontend" / "dist" / "assets"
scripts = list(assets.glob("*.js"))
if not scripts:
    raise SystemExit("Build the frontend first")
size = sum(len(gzip.compress(path.read_bytes())) for path in scripts)
print(f"JS: {size / 1024:.1f} KiB gzipped across {len(scripts)} chunks; budget 200 KiB")
if size > 200 * 1024:
    raise SystemExit("JavaScript budget exceeded")
