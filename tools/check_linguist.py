#!/usr/bin/env python3
"""Verify the exact 20-language byte balance using GitHub Linguist itself."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SIZE = 16_384
MANIFEST = json.loads((ROOT / "tools" / "manifest.json").read_text(encoding="utf-8"))


def fail(message):
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    if len(MANIFEST) != 20:
        fail(f"manifest must contain 20 entries, got {len(MANIFEST)}")

    expected = {item["language"]: SIZE for item in MANIFEST}
    if len(expected) != 20:
        fail("manifest language names are not unique")

    source_dir = ROOT / "src"
    actual_source_files = {path.name for path in source_dir.iterdir() if path.is_file()}
    expected_source_files = {item["file"] for item in MANIFEST}
    if actual_source_files != expected_source_files:
        fail(
            "src/ file set differs from tools/manifest.json: "
            f"missing={sorted(expected_source_files - actual_source_files)}, "
            f"extra={sorted(actual_source_files - expected_source_files)}"
        )

    native_cs = [
        path for path in (ROOT / "native").rglob("*.cs")
        if not {"obj", "bin"}.intersection(path.parts)
    ]
    for item in MANIFEST:
        source = source_dir / item["file"]
        total = source.stat().st_size
        if item["language"] == "C#":
            total += sum(path.stat().st_size for path in native_cs)
        if total != SIZE:
            fail(f"{item['language']}: expected {SIZE} bytes, got {total}")

    try:
        result = subprocess.run(
            ["github-linguist", "--json"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except FileNotFoundError:
        fail("github-linguist is not installed")
    except subprocess.CalledProcessError as exc:
        fail(f"github-linguist failed: {exc.stderr.strip()}")

    try:
        detected = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        fail(f"could not parse github-linguist JSON: {exc}")

    detected_sizes = {
        language: int(details["size"])
        for language, details in detected.items()
    }
    if detected_sizes != expected:
        missing = sorted(set(expected) - set(detected_sizes))
        extra = sorted(set(detected_sizes) - set(expected))
        wrong = {
            language: detected_sizes.get(language)
            for language in expected
            if detected_sizes.get(language) != SIZE
        }
        fail(
            "GitHub Linguist breakdown mismatch: "
            f"missing={missing}, extra={extra}, wrong_sizes={wrong}"
        )

    wrong_percentages = {
        language: details.get("percentage")
        for language, details in detected.items()
        if details.get("percentage") != "5.00"
    }
    if wrong_percentages:
        fail(f"languages not at 5.00%: {wrong_percentages}")

    total = sum(detected_sizes.values())
    if total != SIZE * 20:
        fail(f"expected {SIZE * 20} detected bytes, got {total}")

    for language in sorted(detected):
        print(f"{language:12} {detected[language]['size']:6} bytes  {detected[language]['percentage']}%")
    print(f"PASS: {len(detected)} languages, {total} bytes, exactly 5.00% each.")


if __name__ == "__main__":
    main()
