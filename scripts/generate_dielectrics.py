
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GROUPS = [
    (1,   3,  64, 2.7),
    (4,   5,  80, 2.7),
    (6,   7, 112, 2.7),
    (8,   9, 160, 2.8),
    (10, 11, 240, 2.8),
    (12, 13, 360, 3.0),
    (14, 15, 800, 3.5),
]

layers = {}

for first, last, height, epsilon in GROUPS:
    for number in range(first, last + 1):
        layers[f"met{number}"] = {
            "height_nm": height,
            "epsilon_r": epsilon,
        }

data = {
    "vacuum_permittivity_f_per_m": 8.8541878128e-12,
    "fringe_coefficient": 0.5,
    "layers": layers,
}

output = ROOT / "tech/dielectrics.json"

output.write_text(
    json.dumps(data, indent=4) + "\n"
)

print(f"Generated {len(layers)} dielectric definitions")

