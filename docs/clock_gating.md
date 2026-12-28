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

## Clock buffers and clock inverters

`CLKBUF_X8`, `CLKBUF_X12`, `CLKBUF_X16`, `CLKBUF_X20`, `CLKBUF_X24`,
and `CLKBUF_X32` are non-inverting buffers with input `A` and output `Y`.
`CLKINV_X8`, `CLKINV_X12`, `CLKINV_X16`, `CLKINV_X20`, `CLKINV_X24`, and
`CLKINV_X32` are their inverting counterparts.
LEF marks A as CLOCK and Y as SIGNAL:
the installed TritonCTS requires characterization buffer outputs to be
SIGNAL mterms. Clock intent is carried by the design nets and Liberty.
Liberty marks A as a clock input and marks both families as clock cells.
Their synthetic rise/fall delays and output transitions are balanced to
avoid modeled duty-cycle distortion.

These cells are reserved for **CTS and explicit clock infrastructure**, not
synthesis or data-path buffering. Liberty sets `dont_use : true`, the
ABC-safe Liberty views omit all clock families, and the side-synthesis
check rejects any mapped `CLKBUF_*`, `CLKINV_*`, `ICG_*`, or `ICGT_*` cell.
Preserve explicit instances with your synthesis flow's `keep`/`dont_touch`
controls when necessary. For example:

```verilog
(* keep = 1 *) CLKINV_X24 global_clock_inverter (.A(clk_in), .Y(global_clk));
```

Clock inverters must be used in pairs on a root-to-sink clock path to
preserve polarity; Qflow CTS automatically inserts inverter pairs when
clock inverters are selected. The ordinary `BUF_X*` cells remain available
to synthesis for signal fanout.

### Explicit supplies and synthetic internal power

All logical Liberty cells have VDD/VSS `pg_pin` definitions. Both generated
Verilog views expose matching supplies when `USE_POWER_PINS` is defined;
the default signal-only interface remains compatible with existing flows.
Clock devices and ICGs have explicit 0.2 ns max transition, synthetic leakage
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

`check_icg.py` also accepts `--iverilog`, `--vvp`, `--yosys`, and
`--skip-simulation` paths/options. It tests every old/new EN/TE combination
across high and low clock phases on all twelve ICG models, checks clock buffers
and clock inverters, and proves that `clockgate -liberty` refuses the
`dont_use` clock devices. The PDK build and side-synthesis checks both fail
if a clock device becomes visible to synthesis.

For Yosys designs with clock enables, run this after `proc; opt` and
before flip-flop technology mapping:

```tcl
clockgate -liberty libs.ref/edu14_sc/lib/edu14_sc__tt_025C_0v80.lib
```

The commands are valid Yosys syntax, but EDU14 intentionally marks ICGs
`dont_use`, so automatic inference must produce zero clock devices. Enable
clock gating only in a dedicated explicit clock-flow stage.
