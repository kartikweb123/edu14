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
corner_data = load("corners.json")

rho = (
    technology["electrical"]["effective_metal_resistivity_nohm_m"]
    * 1e-9
)

epsilon0 = dielectrics["vacuum_permittivity_f_per_m"]
alpha = dielectrics["fringe_coefficient"]


def build_model(corner):
    r_scale = corner["wire"]["resistance_scale"]
    c_scale = corner["wire"]["capacitance_scale"]

    model = {
        "technology": "edu14",
        "corner": corner["name"],
        "pvt": {
            "process": corner["process"],
            "voltage": corner["voltage"],
            "temperature_c": corner["temperature_c"],
        },
        "wire_scaling": {
            "resistance": r_scale,
            "capacitance": c_scale,
        },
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

        sheet_resistance = (rho / thickness) * r_scale
        resistance_per_um = (
            rho / (width * thickness)
        ) * 1e-6 * r_scale

        area_cap = (epsilon / height) * c_scale
        edge_cap = alpha * epsilon * 1e6 * c_scale
        ground_cap = (
            area_cap * width_nm / 1000
            + 2 * edge_cap
        )
        coupling_cap = (
            epsilon * thickness / spacing
        ) * 1e6 * c_scale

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
            "resistance_ohm": via["resistance"] * r_scale,
            "capacitance_pf": 0.0,
        }

    return model


def write_tcl(model, path):
    lines = [
        f"# Generated edu14 RC configuration: {model['corner']}",
        "# Resistance: kohm/um",
        "# Capacitance: pF/um",
        "",
    ]

    for name, rc in model["layers"].items():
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
    path.write_text("\n".join(lines))


OPENROAD.mkdir(parents=True, exist_ok=True)
nominal = corner_data["nominal"]

for corner in corner_data["corners"]:
    name = corner["name"]
    model = build_model(corner)

    model_path = TECH / f"rc_{name}.json"
    model_path.write_text(json.dumps(model, indent=4) + "\n")
    write_tcl(model, OPENROAD / f"rc_{name}.tcl")

    if name == nominal:
        (TECH / "rc.json").write_text(
            json.dumps(model, indent=4) + "\n"
        )
        write_tcl(model, OPENROAD / "rc.tcl")

    met3 = model["layers"]["met3"]
    print(
        f"{name:<16} "
        f"met3 R={met3['resistance_ohm_per_um']:.6f} ohm/um "
        f"Cg={met3['ground_capacitance_pf_per_um'] * 1000:.6f} fF/um "
        f"wire-delay-scale="
        f"{corner['wire']['resistance_scale'] * corner['wire']['capacitance_scale']:.3f}"
    )
    print(f"  {model_path}")

print("EDU14 RC GENERATION PASS")
