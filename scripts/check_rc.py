
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

model = json.loads(
    (ROOT / "tech/rc.json").read_text()
)

layers = model["layers"]
vias = model["vias"]

assert len(layers) == 15
assert len(vias) == 14

assert model["units"] == {
    "length": "um",
    "resistance": "ohm",
    "capacitance": "pf",
}

previous_r = math.inf

for i in range(1, 16):
    name = f"met{i}"
    rc = layers[name]

    for key, value in rc.items():
        assert math.isfinite(value), (name, key)
        assert value > 0, (name, key)

    width_um = rc["width_nm"] / 1000

    expected_r = (
        rc["sheet_resistance_ohm_sq"] / width_um
    )

    assert math.isclose(
        rc["resistance_ohm_per_um"],
        expected_r,
        rel_tol=1e-9,
    )

    expected_c = (
        rc["area_capacitance_pf_per_um2"] * width_um
        + 2 * rc["edge_capacitance_pf_per_um"]
    )

    assert math.isclose(
        rc["ground_capacitance_pf_per_um"],
        expected_c,
        rel_tol=1e-9,
    )

    resistance = rc["resistance_ohm_per_um"]

    assert resistance <= previous_r + 1e-9

    previous_r = resistance

    print(f"{name}: PASS")


for i in range(1, 15):
    name = f"via{i}"
    via = vias[name]

    assert via["resistance_ohm"] > 0
    assert via["capacitance_pf"] >= 0

    print(f"{name}: PASS")


print("\nEDU14 RC MODEL CHECK PASS")

