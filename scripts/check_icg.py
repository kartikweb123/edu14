"""Simulate all ICGs and check automatic Liberty-based Yosys inference."""

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build/icg_checks"
LIB = ROOT / "libs.ref/edu14_sc/lib/edu14_sc__tt_025C_0v80.lib"
VERILOG = ROOT / "libs.ref/edu14_sc/verilog"
TESTS = ROOT / "scripts/tests"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--iverilog", default="iverilog")
parser.add_argument("--vvp", default="vvp")
parser.add_argument("--yosys", default="yosys")
args = parser.parse_args()

BUILD.mkdir(parents=True, exist_ok=True)

subprocess.run([
    args.iverilog, "-g2012", "-s", "icg_tb", "-o", str(BUILD / "icg_tb"),
    str(VERILOG / "edu14_sc.v"), str(TESTS / "icg_tb.v"),
], check=True)
subprocess.run([args.vvp, str(BUILD / "icg_tb")], check=True)

# Verify both default selection and the test-enable fallback. The test
# control must be tied low when it isn't used by the functional design.
for family in ["ICG", "ICGT"]:
    exclusions = ""
    if family == "ICGT":
        exclusions = " ".join(
            f"-dont_use ICG_X{strength}" for strength in [1, 2, 4, 8, 12]
        )
    output = BUILD / f"{family}.json"
    commands = [
        f'read_verilog -lib "{VERILOG / "edu14_sc__blackbox.v"}"',
        f'read_verilog "{TESTS / "icg_inference.v"}"',
        "hierarchy -top icg_inference",
        "proc",
        "opt",
        f'clockgate -liberty "{LIB}" {exclusions}',
        f'write_json "{output}"',
    ]
    subprocess.run([args.yosys, "-Q", "-T", "-p", "; ".join(commands)], check=True)
    cells = json.loads(output.read_text())["modules"]["icg_inference"]["cells"]
    gates = [c for c in cells.values() if c["type"].startswith(("ICG_", "ICGT_"))]
    assert len(gates) == 1, f"Expected one clock gate: {gates}"
    assert gates[0]["type"] == f"{family}_X1"
    assert set(gates[0]["connections"]) == (
        {"CLK", "EN", "GCLK", "TE"} if family == "ICGT" else {"CLK", "EN", "GCLK"}
    )
    if family == "ICGT":
        assert gates[0]["connections"]["TE"] == ["0"]
    assert not any(c["type"].startswith("$dffe") for c in cells.values())
    assert any(c["type"] == "$dff" for c in cells.values())

print("EDU14 ICG INFERENCE PASS (ICG and ICGT, TE tied low)")
