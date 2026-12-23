import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# cut, spacing, lower enclosure, upper enclosure, resistance
SPECS = [
    (20,  28,  4,   4,   10.0),
    (20,  28,  4,   4,   10.0),
    (20,  28,  4,   8,   10.0),
    (24,  36,  6,   6,    8.0),
    (24,  36,  6,  16,    8.0),
    (40,  48,  8,   8,    4.0),
    (40,  48,  8,  20,    4.0),
    (56,  64, 12,  12,    2.0),
    (56,  64, 12,  32,    2.0),
    (80, 100, 20,  20,    1.0),
    (80, 100, 20,  50,    1.0),
    (120, 140, 30, 30,    0.5),
    (120, 140, 30, 140,   0.5),
    (280, 320, 60, 60,    0.1),
]

vias = []

for number, spec in enumerate(SPECS, start=1):
    cut, spacing, lower, upper, resistance = spec

    vias.append({
        "name": f"via{number}",
        "cut_size": cut,
        "cut_spacing": spacing,
        "lower_enclosure": lower,
        "upper_enclosure": upper,
        "resistance": resistance,
    })

data = {
    "units": "nm",
    "resistance_units": "ohm",
    "vias": vias,
}

output = ROOT / "tech" / "vias.json"

output.write_text(
    json.dumps(data, indent=4) + "\n"
)

print(f"Generated {len(vias)} via layers")
print(f"Output: {output}")
