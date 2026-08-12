#!/usr/bin/env python3
"""Sanity-check a BodyTwin capture session pulled off the headset.

Run this on the processing laptop after pulling a session with
tools/adb/pull-capture-session.sh, before feeding it to Nerfstudio. Checks structural
integrity only (files present, transforms.json internally consistent) — it does not
judge image quality, coverage, or reconstruction viability; see
docs/manual-test-checklist.md for that.

Usage:
    python3 tools/validate_session.py /path/to/captures/session_20260101_120000
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

try:
    from PIL import Image  # type: ignore

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def fail(msg: str) -> None:
    print(f"  [FAIL] {msg}")


def warn(msg: str) -> None:
    print(f"  [WARN] {msg}")


def ok(msg: str) -> None:
    print(f"  [ OK ] {msg}")


def validate_session(session_dir: Path) -> bool:
    passed = True

    print(f"Validating {session_dir}")

    transforms_path = session_dir / "transforms.json"
    metadata_path = session_dir / "session_metadata.json"
    images_dir = session_dir / "images"
    depth_dir = session_dir / "depth"

    for required in (transforms_path, images_dir):
        if not required.exists():
            fail(f"missing required path: {required}")
            passed = False

    if not transforms_path.exists() or not images_dir.exists():
        return False  # can't continue meaningfully

    try:
        transforms = json.loads(transforms_path.read_text())
        ok("transforms.json is valid JSON")
    except json.JSONDecodeError as exc:
        fail(f"transforms.json is not valid JSON: {exc}")
        return False

    for key in ("fl_x", "fl_y", "cx", "cy", "w", "h", "frames"):
        if key not in transforms:
            fail(f"transforms.json missing required key '{key}'")
            passed = False

    frames = transforms.get("frames", [])
    if not frames:
        fail("transforms.json has zero frames")
        passed = False
    else:
        ok(f"transforms.json lists {len(frames)} frames")

    seen_paths = set()
    translations = []
    prev_pos = None
    bad_matrix_count = 0

    for i, entry in enumerate(frames):
        file_path = entry.get("file_path")
        matrix = entry.get("transform_matrix")

        if not file_path:
            fail(f"frame {i} missing file_path")
            passed = False
            continue

        if file_path in seen_paths:
            fail(f"duplicate file_path in transforms.json: {file_path}")
            passed = False
        seen_paths.add(file_path)

        full_path = session_dir / file_path
        if not full_path.exists():
            fail(f"frame {i} references missing file: {full_path}")
            passed = False
            continue

        if not matrix or len(matrix) != 4 or any(len(row) != 4 for row in matrix):
            bad_matrix_count += 1
            continue

        last_row = matrix[3]
        if any(abs(v - expected) > 1e-3 for v, expected in zip(last_row, (0, 0, 0, 1))):
            bad_matrix_count += 1

        pos = (matrix[0][3], matrix[1][3], matrix[2][3])
        if prev_pos is not None:
            translations.append(math.dist(pos, prev_pos))
        prev_pos = pos

        if HAS_PIL:
            try:
                with Image.open(full_path) as img:
                    if img.size != (transforms.get("w"), transforms.get("h")):
                        warn(
                            f"frame {i} image size {img.size} does not match "
                            f"transforms.json w/h ({transforms.get('w')}, {transforms.get('h')})"
                        )
            except Exception as exc:  # noqa: BLE001 - report and continue
                fail(f"frame {i} image failed to open: {exc}")
                passed = False

    if bad_matrix_count:
        fail(f"{bad_matrix_count} frame(s) have a malformed transform_matrix (expected 4x4, last row [0,0,0,1])")
        passed = False
    else:
        ok("all transform_matrix entries are well-formed 4x4 matrices")

    if not HAS_PIL:
        warn("Pillow not installed — skipping per-image dimension checks (pip install pillow for full validation)")

    image_files = sorted(images_dir.glob("*.jpg"))
    if len(image_files) != len(frames):
        warn(
            f"images/ contains {len(image_files)} files but transforms.json lists {len(frames)} frames "
            "(orphaned or missing files?)"
        )

    if depth_dir.exists():
        depth_files = sorted(depth_dir.glob("*.png"))
        if len(depth_files) not in (0, len(frames)):
            warn(f"depth/ contains {len(depth_files)} files, neither 0 nor matching {len(frames)} RGB frames")

    if translations:
        avg = sum(translations) / len(translations)
        print(f"  Frame-to-frame camera translation: avg {avg:.3f} m, max {max(translations):.3f} m")
        if avg < 0.005:
            warn("average inter-frame translation is very small — check the capture mode/thresholds match intent")

    if metadata_path.exists():
        try:
            metadata = json.loads(metadata_path.read_text())
            ok(f"session_metadata.json: mode={metadata.get('captureMode')}, frameCount={metadata.get('frameCount')}")
            if metadata.get("frameCount") != len(frames):
                warn(
                    f"session_metadata.json frameCount ({metadata.get('frameCount')}) "
                    f"!= transforms.json frame count ({len(frames)})"
                )
        except json.JSONDecodeError as exc:
            fail(f"session_metadata.json is not valid JSON: {exc}")
            passed = False
    else:
        warn("session_metadata.json not found (non-fatal, but you lose session bookkeeping)")

    return passed


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2

    session_dir = Path(sys.argv[1]).expanduser().resolve()
    if not session_dir.is_dir():
        print(f"Not a directory: {session_dir}")
        return 2

    passed = validate_session(session_dir)
    print()
    print("PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
