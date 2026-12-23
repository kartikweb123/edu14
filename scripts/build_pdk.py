
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STAGES = [
    "generate_layers.py",
    "generate_vias.py",
    "generate_dielectrics.py",
    "generate_rc.py",
    "generate_tech_lef.py",
    "generate_cell_spec.py",
    "generate_cell_lef.py",
    "generate_liberty.py",
    "generate_verilog.py",
    "generate_pdn.py",
    "generate_klayout.py",
    "check_cell_areas.py",
    "check_pin_access.py",
    "check_rc.py",
]

for stage in STAGES:
    print(f"\n{'=' * 60}", flush=True)
    print(f"RUNNING: {stage}", flush=True)
    print(f"{'=' * 60}", flush=True)

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / stage),
        ],
        cwd=ROOT,
        check=True,
    )

print("\n" + "=" * 60)
print("EDU14 V2 PDK BUILD SUCCESS")
print("=" * 60)

