# Integrated clock gates

The library includes twelve synthetic ICG cells:

| Family | Strengths | Inputs | Output |
| --- | --- | --- | --- |
| `ICG` | X1, X2, X4, X6, X8, X12 | CLK, EN | GCLK |
| `ICGT` | X1, X2, X4, X6, X8, X12 | CLK, EN, TE | GCLK |

These gate clocks for positive-edge-triggered logic. A low-transparent
latch captures `EN` (`EN | TE` for ICGT), and `GCLK = CLK & latched_enable`.
Changing either enable during CLK's high phase does not truncate or
create a clock pulse. TE is a pre-latch, active-high test override, not
an asynchronous clock bypass; tie it low when unused.

There is no reset or initial state. Start CLK low to establish a known
latch value before expecting a valid gated rising edge. Real usage must
meet the rising-edge setup/hold checks on EN and TE.

Liberty includes `latch_posedge` clock-gating classification, gate-pin
attributes, internal latch state, rising-edge enable/test setup and hold
constraints, and positive-unate CLK-to-GCLK propagation tables. LEF marks
both CLK and GCLK as clock pins. Functional and blackbox Verilog views
are provided.

All dimensions, capacitances and timing values are **educational
placeholders**, not transistor-level characterization or signoff data.

## Global-clock buffers (not CTS buffers)

`CLKBUF_X8`, `CLKBUF_X12`, `CLKBUF_X16`, `CLKBUF_X20`, `CLKBUF_X24`,
and `CLKBUF_X32` are non-inverting buffers with input `A` and output `Y`.
LEF marks A as CLOCK and Y as SIGNAL:
the installed TritonCTS requires characterization buffer outputs to be
SIGNAL mterms. Clock intent is carried by the design nets and Liberty.
Liberty marks A as a clock input. Their synthetic rise/fall delays and output
transitions are balanced to avoid modeled duty-cycle distortion.

These cells are for **explicit global-clock instantiation**, not automatic
CTS or data-path buffering. Liberty sets `dont_use : true`. Preserve
explicit instances with your synthesis flow's `keep`/`dont_touch` controls
when necessary. For example:

```verilog
(* keep = 1 *) CLKBUF_X24 global_clock_buffer (.A(clk_in), .Y(global_clk));
```

Tool handling of `dont_use` varies: exclude `CLKBUF_*` from downstream CTS
buffer/root-buffer lists as well, and never explicitly select them as CTS
buffers. This PDK update does not change any downstream flow configuration.
The ordinary `BUF_X*` cells remain unchanged and available for CTS.

### Explicit supplies and synthetic internal power

All logical Liberty cells have VDD/VSS `pg_pin` definitions. Both generated
Verilog views expose matching supplies when `USE_POWER_PINS` is defined;
the default signal-only interface remains compatible with existing flows.
Clock buffers and ICGs have explicit 0.2 ns max transition, synthetic leakage
of strength nW, and scalar internal energy of 0.001*strength pJ per output
transition. These are educational placeholders, not transistor measurements.

## Regeneration

Run `python3 scripts/build_pdk.py` to rebuild the PDK, or run only:

```sh
python3 scripts/generate_cell_spec.py
python3 scripts/generate_cell_lef.py
python3 scripts/generate_liberty.py
python3 scripts/generate_verilog.py
python3 scripts/check_cell_areas.py
python3 scripts/check_pin_access.py
```

## Validation and synthesis

With Icarus Verilog and Yosys on PATH:

```sh
python3 scripts/check_icg.py
openroad -exit scripts/check_cell_lef.tcl
openroad -exit scripts/check_liberty.tcl
```

`check_icg.py` also accepts `--iverilog`, `--vvp`, and `--yosys` executable
paths. It tests every old/new EN/TE combination across high and low clock
phases on all ten ICG models, checks all three clock buffers, and checks
Liberty-based inference of both
families, including automatic TE tie-low.

For Yosys designs with clock enables, run this after `proc; opt` and
before flip-flop technology mapping:

```tcl
clockgate -liberty libs.ref/edu14_sc/lib/edu14_sc__tt_025C_0v80.lib
```

This adds cells and enables discovery; it does not automatically enable
clock gating in a downstream LibreLane or other synthesis configuration.
