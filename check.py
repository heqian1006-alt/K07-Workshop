"""Smoke checks for an unmodified checkout. Only the Python standard library is needed."""
import ast
import json
from pathlib import Path

root = Path(__file__).resolve().parent
sources = [path for folder in ("assembly", "film", "model", "examples")
           for path in (root / folder).rglob("*.py")]
for path in sources:
    ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
base = root / "assembly"
parts, materials = json.loads((base / "parts.json").read_text(encoding="utf8"))
assert len({row[0] for row in parts}) == len(parts) == 362
assert len(materials) == 43
n = sum(row[-1] for row in parts)
assert n == 3627704
assert (base / "Assembly.blend").stat().st_size > 10000000
cache = base / "hull.bin"
if cache.exists():
    assert cache.stat().st_size == n * 96
print(f"OK | {len(sources)} scripts | {len(parts)} meshes | {n:,} triangles | cache={cache.exists()}")
