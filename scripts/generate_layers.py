import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# first, last, width, spacing, pitch, thickness
GROUPS = [
    (1,  3,  28,  28,  64,  56),
    (4,  5,  36,  36,  80,  72),
    (6,  7,  56,  48, 112, 112),
    (8,  9,  80,  64, 160, 160),
    (10, 11, 120, 100, 240, 240),
    (12, 13, 180, 140, 360, 360),
    (14, 15, 400, 320, 800, 800),
]

layers = []

for first, last, width, spacing, pitch, thickness in GROUPS:
    for number in range(first, last + 1):
        assert pitch >= width + spacing

        layers.append({
            "name": f"met{number}",
            "direction": (
                "HORIZONTAL" if number % 2
                else "VERTICAL"
            ),
            "width": width,
            "spacing": spacing,
            "pitch": pitch,
            "offset": pitch // 2,
            "thickness": thickness,
        })

data = {
    "units": "nm",
    "routing_layers": layers,
}

output = ROOT / "tech" / "layers_v2.json"

output.write_text(
    json.dumps(data, indent=4) + "\n"
)

print(f"Generated {len(layers)} routing layers")
print(f"Output: {output}")
