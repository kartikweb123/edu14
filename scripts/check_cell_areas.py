
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

lef = (
    ROOT / "libs.ref/edu14_sc/lef/edu14_sc.lef"
).read_text()

lib = (
    ROOT / "libs.ref/edu14_sc/lib"
    / "edu14_sc__tt_025C_0v80.lib"
).read_text()

catalog = json.loads(
    (ROOT / "tech/cells.json").read_text()
)["cells"]
expected_total = len(catalog)
expected_physical = sum(
    cell["kind"] == "physical"
    for cell in catalog
)
expected_logical = expected_total - expected_physical

lef_areas = {}
lib_areas = {}

for match in re.finditer(
    r"MACRO\s+(\S+).*?"
    r"SIZE\s+([\d.]+)\s+BY\s+([\d.]+)\s*;",
    lef,
    re.S,
):
    name, width, height = match.groups()
    lef_areas[name] = float(width) * float(height)

for match in re.finditer(
    r"cell\s*\(\s*(\w+)\s*\)\s*\{"
    r"\s*area\s*:\s*([\d.]+)\s*;",
    lib,
):
    name, area = match.groups()
    lib_areas[name] = float(area)

errors = []

for name, area in lib_areas.items():
    if name not in lef_areas:
        errors.append(f"Missing LEF macro: {name}")
        continue

    if abs(area - lef_areas[name]) > 1e-8:
        errors.append(
            f"{name}: LEF={lef_areas[name]}, LIB={area}"
        )

physical = set(lef_areas) - set(lib_areas)

print(f"LEF cells     : {len(lef_areas)}")
print(f"Liberty cells : {len(lib_areas)}")
print(f"Physical only : {len(physical)}")
print(f"Area errors   : {len(errors)}")

for error in errors:
    print(error)

assert len(lef_areas) == expected_total
assert len(lib_areas) == expected_logical
assert len(physical) == expected_physical
assert not errors

print("EDU14 CELL AREA CHECK PASS")

