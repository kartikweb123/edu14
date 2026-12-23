
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TECHNOLOGY = json.loads(
    (ROOT / "tech/technology.json").read_text()
)

SC = TECHNOLOGY["standard_cell"]

SITE_WIDTH_NM = SC["site_width_nm"]
CELL_HEIGHT_NM = SC["cell_height_nm"]


def signal_pins(cell):
    return cell["inputs"] + cell["outputs"]


def minimum_sites(cell):
    count = len(signal_pins(cell))

    if count == 0:
        return 1

    return 2 * count + 1


def cell_sites(cell):
    return max(
        cell["sites"],
        minimum_sites(cell),
    )


def cell_width_nm(cell):
    return cell_sites(cell) * SITE_WIDTH_NM


def cell_height_nm(cell):
    return CELL_HEIGHT_NM


def cell_area_um2(cell):
    return (
        cell_width_nm(cell)
        * cell_height_nm(cell)
        / 1_000_000
    )


def pin_rectangles(cell):
    width = SC["signal_pin_width_nm"]
    height = SC["signal_pin_height_nm"]
    spacing = SC["signal_pin_center_spacing_nm"]

    center_y = CELL_HEIGHT_NM // 2
    first_x = SITE_WIDTH_NM // 2

    rectangles = {}

    for index, pin in enumerate(signal_pins(cell)):
        center_x = first_x + index * spacing

        rectangles[pin] = (
            center_x - width // 2,
            center_y - height // 2,
            center_x + width // 2,
            center_y + height // 2,
        )

    return rectangles

