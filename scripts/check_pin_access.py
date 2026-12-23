
import json
from pathlib import Path

from cell_geometry import (
    cell_width_nm,
    cell_height_nm,
    pin_rectangles,
)

ROOT = Path(__file__).resolve().parents[1]

cells = json.loads(
    (ROOT / "tech/cells.json").read_text()
)["cells"]

# VIA3_DEFAULT lower metal rectangle is 28 x 28 nm.
VIA_HALF = 14

# met3 horizontal routing tracks.
TRACK_PITCH = 64
TRACK_OFFSET = 32


def transform(rect, width, height, orientation):
    x1, y1, x2, y2 = rect

    if orientation in ("FN", "S"):
        x1, x2 = width - x2, width - x1

    if orientation in ("FS", "S"):
        y1, y2 = height - y2, height - y1

    return x1, y1, x2, y2


def count_access_points(rect, width, height):
    x1, y1, x2, y2 = rect
    count = 0

    for x in range(40, width, 80):
        for y in range(TRACK_OFFSET, height, TRACK_PITCH):
            if (
                x1 <= x - VIA_HALF
                and x + VIA_HALF <= x2
                and y1 <= y - VIA_HALF
                and y + VIA_HALF <= y2
            ):
                count += 1

    return count


checked = 0
failures = []
minimum = float("inf")

for cell in cells:
    width = cell_width_nm(cell)
    height = cell_height_nm(cell)

    for pin, rect in pin_rectangles(cell).items():
        for orientation in ["N", "FS", "FN", "S"]:
            transformed = transform(
                rect, width, height, orientation
            )

            count = count_access_points(
                transformed, width, height
            )

            checked += 1
            minimum = min(minimum, count)

            if count < 3:
                failures.append(
                    (cell["name"], pin, orientation, count)
                )

print(f"Pin orientation checks : {checked}")
print(f"Minimum access points  : {minimum}")
print(f"Failures               : {len(failures)}")

for failure in failures:
    print(failure)

if failures:
    raise SystemExit("PIN ACCESS CHECK FAILED")

print("EDU14 PIN ACCESS PASS")

