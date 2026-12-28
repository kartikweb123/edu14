"""Simulate clock devices and prove synthesis excludes them."""

import argparse
import json
import re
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
parser.add_argument("--skip-simulation", action="store_true")
args = parser.parse_args()

BUILD.mkdir(parents=True, exist_ok=True)

if not args.skip_simulation:
    subprocess.run([
        args.iverilog, "-g2012", "-s", "icg_tb", "-o", str(BUILD / "icg_tb"),
        str(VERILOG / "edu14_sc.v"), str(TESTS / "icg_tb.v"),
    ], check=True)
    subprocess.run([args.vvp, str(BUILD / "icg_tb")], check=True)

full_text = LIB.read_text()
abc_text = (
    ROOT / "libs.ref/edu14_sc/lib"
    / "edu14_sc__tt_025C_0v80__abc.lib"
).read_text()

for name in ["CLKBUF_X8", "CLKINV_X8", "ICG_X1", "ICGT_X1"]:
    match = re.search(
        rf"\bcell \({re.escape(name)}\) \{{(.*?)^    \}}",
        full_text,
        re.MULTILINE | re.DOTALL,
    )
    assert match is not None, f"Missing clock device {name}"
    assert "dont_use : true;" in match.group(1), f"{name} is not dont_use"

assert not re.search(
    r"\bcell \((?:CLKBUF|CLKINV|ICG|ICGT)_", abc_text
), "ABC Liberty must not contain clock devices"

# Even explicit clock-gate inference must refuse dont_use clock devices.
output = BUILD / "clockgate_exclusion.json"
commands = [
    f'read_verilog -lib "{VERILOG / "edu14_sc__blackbox.v"}"',
    f'read_verilog "{TESTS / "icg_inference.v"}"',
    "hierarchy -top icg_inference",
    "proc",
    "opt",
    f'clockgate -liberty "{LIB}"',
    f'write_json "{output}"',
]
subprocess.run([args.yosys, "-Q", "-T", "-p", "; ".join(commands)], check=True)
cells = json.loads(output.read_text())["modules"]["icg_inference"]["cells"]
clock_cells = [
    cell for cell in cells.values()
    if cell["type"].startswith(("CLKBUF_", "CLKINV_", "ICG_", "ICGT_"))
]
assert not clock_cells, f"Synthesis inferred clock devices: {clock_cells}"
assert any(cell["type"] == "$dffe" for cell in cells.values())

print("EDU14 CLOCK SIMULATION AND SYNTHESIS EXCLUSION PASS")
