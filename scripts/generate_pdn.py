
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "libs.tech/openroad"

config = json.loads(
    (ROOT / "tech/pdn.json").read_text()
)

power = config["power_net"]
ground = config["ground_net"]
domain = config["voltage_domain"]
grid = config["grid_name"]
profile_pins = config.get("profile_pins", {})

rails = config["rails"]

stripes = {
    stripe["layer"]: stripe
    for stripe in config["stripes"]
}


def generate(profile, layers):
    lines = [
        f"# EDU14 PDN profile: {profile}",
        "",
        "add_global_connection "
        f"-net {power} "
        "-inst_pattern {.*} "
        f"-pin_pattern {{^{power}$}} -power",

        "add_global_connection "
        f"-net {ground} "
        "-inst_pattern {.*} "
        f"-pin_pattern {{^{ground}$}} -ground",

        "",
        "global_connect",
        "",
        f"set_voltage_domain -name {domain} "
        f"-power {power} -ground {ground}",

        "",
        f"define_pdn_grid -name {grid}"
        + (
            " -pins {" + " ".join(profile_pins[profile]) + "}"
            if profile_pins.get(profile)
            else ""
        )
        + " "
        f"-voltage_domains {domain}",

        "",
        f"add_pdn_stripe -grid {grid} "
        f"-layer {rails['layer']} "
        f"-width {rails['width']} "
        "-followpins",
        "",
    ]

    for layer in layers:
        if layer == rails["layer"]:
            continue

        stripe = stripes[layer]

        lines.append(
            f"add_pdn_stripe -grid {grid} "
            f"-layer {layer} "
            f"-width {stripe['width']} "
            f"-pitch {stripe['pitch']} "
            f"-spacing {stripe['spacing']} "
            f"-offset {stripe['offset']}"
        )

    lines.append("")

    for lower, upper in zip(layers, layers[1:]):
        lines.append(
            f"add_pdn_connect -grid {grid} "
            f"-layers {{{lower} {upper}}}"
        )

    lines.extend([
        "",
        "pdngen",
        "",
        f"check_power_grid -net {power}",
        f"check_power_grid -net {ground}",
        "",
        f'puts "EDU14 PDN {profile.upper()} COMPLETED"',
        "",
    ])

    path = OUTPUT / f"pdn_{profile}.tcl"

    path.write_text("\n".join(lines))

    print(f"Generated {path}")


OUTPUT.mkdir(parents=True, exist_ok=True)

for profile, layers in config["profiles"].items():
    generate(profile, layers)

print("EDU14 PDN GENERATION PASS")

