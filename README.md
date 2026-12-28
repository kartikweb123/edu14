# EDU14 synthetic educational PDK

EDU14 is a synthetic digital place-and-route abstraction for teaching and
experimentation with OpenROAD, Yosys, and KLayout. It provides technology
LEF, standard-cell LEF, Liberty timing views, behavioral and blackbox
Verilog, RC models, power-grid profiles, and viewer configuration.

It does not contain transistor-level GDS, device models, foundry design
rules, LVS, antenna rules, or manufacturing stream layers. All physical,
timing, and power values are educational placeholders.

## Current library

The catalog contains 306 unique standard cells:

- 206 combinational cells
- 72 sequential cells
- 12 integrated clock gates
- 2 tie cells
- 14 physical-only cells

Combinational support includes inverters and buffers, clock buffers and
clock inverters, 2-4 input
AND/NAND/OR/NOR/XOR/XNOR gates, AOI21/OAI21/AOI22/OAI22/AO22/OA22 compound
gates, 2/4/8-input multiplexers, and half/full adders. Sequential support
includes single-bit and 2/4/8-bit DFFs, scan DFFs, and clock-enabled DFFs.
Drive strength is provided at X1/X2/X4/X6/X8/X12, with additional inverter,
buffer, and clock-buffer sizes. Physical cells include multiple TAP,
ENDCAP, FILL, and DECAP widths.

## PVT corners

Each corner has a Liberty file and a matching wire RC model:

| Corner | Liberty | RC model | Cell delay | Wire R*C |
| --- | --- | --- | ---: | ---: |
| `tt_025C_0v80` | `edu14_sc__tt_025C_0v80.lib` | `rc_tt_025C_0v80.*` | 1.00x | 1.000x |
| `ss_125C_0v72` | `edu14_sc__ss_125C_0v72.lib` | `rc_ss_125C_0v72.*` | 1.55x | 1.590x |
| `ff_m40C_0v88` | `edu14_sc__ff_m40C_0v88.lib` | `rc_ff_m40C_0v88.*` | 0.62x | 0.648x |

The source of truth is `tech/corners.json`. `rc.json` and `rc.tcl` remain
as nominal-corner aliases for compatibility.

Yosys and ABC consume the companion
`edu14_sc__<corner>__abc.lib` views. These views omit the MUX8 family,
which triggers a crash in current standalone ABC builds, and omit every
clock device (`CLKBUF_*`, `CLKINV_*`, `ICG_*`, and `ICGT_*`) so synthesis
cannot select clock infrastructure. The full Liberty library retains those
cells for OpenSTA, CTS, and explicit instantiation.

## Build and verify

```sh
cd ~/pdk/edu14
python3 scripts/build_pdk.py
```

The Python build regenerates LEF, all Liberty corners, Verilog, RC files,
PDN scripts, and KLayout technology, then runs cell-area, pin-access, and
RC checks.

The optional cell-equivalence suite uses Yosys to compare every logical
behavioral model with an independently generated reference:

```sh
python3 scripts/check_cell_equivalence.py --yosys /usr/bin/yosys
```

It covers all 292 logical cells, including scan flops, enabled flops,
multi-bit flops, adders, MUX8 functions, and integrated clock gates.

## Side synthesis

`scripts/side_synthesis.py` runs a representative RTL block through Yosys
`synth`, `dfflibmap`, and ABC for every corner. It writes a cell
distribution and summary to `build/side_synthesis/report.json`.

With LibreLane checked out at `~/pdk/librelane`:

```sh
cd ~/pdk/edu14
scripts/run_side_synthesis.sh
```

The result identifies which expanded families Yosys selects automatically.
The script fails if synthesis maps any clock buffer, clock inverter, or
integrated clock gate.
Complex cells that exist and parse correctly can still remain unselected if
ABC considers a simpler mapping better.

## Extraction

Pass `--corner` to the extraction driver, or set `EDU14_CORNER`:

```sh
python3 scripts/run_extraction.py \
  --design my_design \
  --odb build/my_design.odb \
  --corner ss_125C_0v72
```

The extractor annotates the SPEF with the selected cell and wire corner.
Its interconnect model remains a simplified educational model and does not
perform full lateral coupling extraction.
