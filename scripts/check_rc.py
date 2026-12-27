import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TECH = ROOT / "tech"

corner_data = json.loads((TECH / "corners.json").read_text())
expected_units = {
    "length": "um",
    "resistance": "ohm",
    "capacitance": "pf",
}

nominal = corner_data["nominal"]
delays = {}

for corner in corner_data["corners"]:
    name = corner["name"]
    model = json.loads(
        (TECH / f"rc_{name}.json").read_text()
    )

    assert model["corner"] == name
    assert len(model["layers"]) == 15
    assert len(model["vias"]) == 14
    assert model["units"] == expected_units

    r_scale = corner["wire"]["resistance_scale"]
    c_scale = corner["wire"]["capacitance_scale"]
    assert math.isclose(
        model["wire_scaling"]["resistance"], r_scale
    )
    assert math.isclose(
        model["wire_scaling"]["capacitance"], c_scale
    )

    previous_r = math.inf

    for i in range(1, 16):
        layer_name = f"met{i}"
        rc = model["layers"][layer_name]

        for key, value in rc.items():
            assert math.isfinite(value), (name, layer_name, key)
            assert value > 0, (name, layer_name, key)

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

    for i in range(1, 15):
        via = model["vias"][f"via{i}"]
        assert via["resistance_ohm"] > 0
        assert via["capacitance_pf"] >= 0

    met3 = model["layers"]["met3"]
    delays[name] = (
        met3["resistance_ohm_per_um"]
        * met3["ground_capacitance_pf_per_um"]
    )
    print(
        f"{name}: {len(model['layers'])} metals, "
        f"{len(model['vias'])} vias, "
        f"R*C scaling={r_scale * c_scale:.3f}"
    )

nominal_model = json.loads((TECH / "rc.json").read_text())
assert nominal_model == json.loads(
    (TECH / f"rc_{nominal}.json").read_text()
)

assert delays["ss_125C_0v72"] > delays[nominal]
assert delays["ff_m40C_0v88"] < delays[nominal]

print("\nEDU14 RC CORNER CHECK PASS")
