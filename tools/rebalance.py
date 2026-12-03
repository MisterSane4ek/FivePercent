"""Append deterministic comment padding to make the 20 Linguist entries equal."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
SIZE = 16_384
MANIFEST = json.loads((ROOT / "tools" / "manifest.json").read_text(encoding="utf-8"))

def comment_for(language, count):
    if language == "HTML":
        prefix, suffix = b"<!--", b"-->"
    elif language == "CSS":
        prefix, suffix = b"/*", b"*/"
    elif language == "Lua":
        prefix, suffix = b"--", b""
    elif language in ("Python", "Ruby", "Shell", "Perl", "Assembly", "PowerShell"):
        prefix, suffix = b"#", b""
    else:
        prefix, suffix = b"//", b""
    required = len(prefix) + len(suffix) + 1
    if count < required:
        raise ValueError(f"{language}: only {count} bytes available for comment padding")
    return prefix + b"." * (count - required) + suffix + b"\n"

native_cs = [
    p for p in (ROOT / "native").rglob("*.cs")
    if not {"obj", "bin"}.intersection(p.parts)
]
for item in MANIFEST:
    path = ROOT / "src" / item["file"]
    current = path.read_bytes()
    target = SIZE - sum(p.stat().st_size for p in native_cs) if item["language"] == "C#" else SIZE
    if len(current) > target:
        raise ValueError(f"{item['language']}: {len(current)} bytes exceeds target {target}")
    if len(current) < target:
        path.write_bytes(current + comment_for(item["language"], target - len(current)))
    if path.stat().st_size != target:
        raise AssertionError(f"{item['language']}: failed to reach {target} bytes")
