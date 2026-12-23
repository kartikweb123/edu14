
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TECH = ROOT / "tech"
OPENROAD = ROOT / "libs.tech/openroad"


def load(name):
    return json.loads((TECH / name).read_text())


technology = load("technology.json")
layers = load("layers_v2.json")["routing_layers"]
vias = load("vias.json")["vias"]
dielectrics = load("dielectrics.json")

rho = (
    technology["electrical"]
    ["effective_metal_resistivity_nohm_m"]
    * 1e-9
)

epsilon0 = dielectrics["vacuum_permittivity_f_per_m"]
alpha = dielectrics["fringe_coefficient"]

model = {
    "technology": "edu14",
    "corner": "tt_025C_0v80",
    "units": {
        "length": "um",
        "resistance": "ohm",
        "capacitance": "pf",
    },
    "layers": {},
    "vias": {},
}

for layer in layers:
    name = layer["name"]

    dielectric = dielectrics["layers"][name]

    width_nm = layer["width"]
    thickness_nm = layer["thickness"]
    spacing_nm = layer["spacing"]

    width = width_nm * 1e-9
    thickness = thickness_nm * 1e-9
    spacing = spacing_nm * 1e-9
    height = dielectric["height_nm"] * 1e-9

    epsilon = epsilon0 * dielectric["epsilon_r"]

    # Ohm per square.
    sheet_resistance = rho / thickness

    # Ohm per micron.
    resistance_per_um = (
        rho / (width * thickness)
    ) * 1e-6

    # F/m^2 is numerically equal to pF/um^2.
    area_cap = epsilon / height

    # Convert F/m to pF/um.
    edge_cap = alpha * epsilon * 1e6

    ground_cap = (
        area_cap * width_nm / 1000
        + 2 * edge_cap
    )

    coupling_cap = (
        epsilon * thickness / spacing
    ) * 1e6

    model["layers"][name] = {
        "width_nm": width_nm,
        "thickness_nm": thickness_nm,
        "sheet_resistance_ohm_sq": sheet_resistance,
        "resistance_ohm_per_um": resistance_per_um,
        "area_capacitance_pf_per_um2": area_cap,
        "edge_capacitance_pf_per_um": edge_cap,
        "ground_capacitance_pf_per_um": ground_cap,
        "coupling_capacitance_pf_per_um": coupling_cap,
    }


for via in vias:
    model["vias"][via["name"]] = {
        "resistance_ohm": via["resistance"],
        "capacitance_pf": 0.0,
    }


output = TECH / "rc.json"

output.write_text(
    json.dumps(model, indent=4) + "\n"
)

# OpenROAD RC configuration.
lines = [
    "# Generated edu14 RC configuration",
    "# Resistance: kohm/um",
    "# Capacitance: pF/um",
    "",
]

for name, rc in model["layers"].items():
    # Convert ohm/um to OpenSTA command units (kohm/um).
    resistance = rc["resistance_ohm_per_um"] / 1000.0
    capacitance = rc["ground_capacitance_pf_per_um"]

    lines.append(
        f"set_layer_rc -layer {name} "
        f"-resistance {resistance:.12f} "
        f"-capacitance {capacitance:.12f}"
    )

lines.extend([
    "",
    "set_wire_rc -signal -layer met3",
    "set_wire_rc -clock -layer met13",
    "",
])

OPENROAD.mkdir(parents=True, exist_ok=True)

(OPENROAD / "rc.tcl").write_text(
    "\n".join(lines)
)

print("=== EDU14 RC MODEL ===")

print(
    f"{'Layer':<8}"
    f"{'R(ohm/um)':>14}"
    f"{'Cg(fF/um)':>14}"
    f"{'Cc(fF/um)':>14}"
)

for name, rc in model["layers"].items():
    print(
        f"{name:<8}"
        f"{rc['resistance_ohm_per_um']:>14.6f}"
        f"{rc['ground_capacitance_pf_per_um'] * 1000:>14.6f}"
        f"{rc['coupling_capacitance_pf_per_um'] * 1000:>14.6f}"
    )

print(f"\nGenerated {output}")
print("EDU14 RC GENERATION PASS")

