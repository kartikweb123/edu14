# KLayout support

KLayout **0.30.7** is installed at:

```sh
export KLAYOUT=/nix/store/c8mymw0gckkiw7lqwnm2l6mqnd99xmzy-klayout-0.30.7/bin/klayout
"$KLAYOUT" -v
```

It is not on the host's default PATH. This installed executable works
outside a Nix shell; its store path may change after toolchain upgrades.

## View a routed DEF

```sh
export PDK=/home/wsl/pdk/edu14_v2
export DEF=/home/wsl/projects/picorv32_clock/runs/custom_flow_validation/detailed_routing/picorv32.def

"$KLAYOUT" -nn "$PDK/libs.tech/klayout/edu14.lyt" "$DEF"
```

The technology loads the technology LEF and standard-cell LEF automatically,
using paths relative to the technology file. It also loads `edu14.lyp`.
Use your own placed, CTS, or routed DEF by changing `DEF`. DEF, not OpenDB
`.odb`, is the supported viewer interchange format.

The generated configuration includes:

* All 15 routing metals and 14 via-cut layers.
* Separate drawing, pin, label, obstruction, blockage, and fill datatypes.
* Cell and die outlines, placement blockages, and regions.
* LEF macro pin geometry, cell boundaries, routing, special routing/PDN,
  and LEF/DEF-defined via geometry.

Layer numbering in `libs.tech/klayout/layers.json` is **viewer-only**:
metals use odd numbers 1–29, cuts use even numbers 2–28, with outlines on
1000/0. These are not foundry mask or manufacturing stream-out assignments.

This dummy PDK supplies **LEF abstracts**, not transistor-level GDS cells.
Seeing cell boundaries, pins, rails, and routing does not mean device masks
exist. Neither the viewer setup nor the import checks are DRC/LVS/signoff.

## Regenerate and verify

The regular `scripts/build_pdk.py` includes technology generation. To
regenerate only the viewer setup:

```sh
python3 "$PDK/scripts/generate_klayout.py"
```

Run the database checks without a display server:

```sh
"$KLAYOUT" -b -r "$PDK/scripts/check_klayout.py" -rd def_file="$DEF"
```

This creates a fixture containing every library cell and every default via.
It checks macro dimensions, all signal and supply pin shapes, cut sizes,
via metal enclosures, all physical layers, and exact routed DEF component
counts. Omitting `-rd def_file=...` checks only the fixture.

Outputs are in `build/klayout/` under the PDK:

* `report.json`: version, fixture results, routed component/via counts, and
  per-layer non-text shape counts (label layers therefore report zero).
* `all_cells_and_vias.def` and `.oas`: all-cell/all-via inspection fixture.
* `<top>.oas`: LEF-abstract-based view of the imported design, not mask layout.

To exercise actual GUI technology loading and save a screenshot without a
display server:

```sh
QT_QPA_PLATFORM=offscreen "$KLAYOUT" -z -nc \
    -nn "$PDK/libs.tech/klayout/edu14.lyt" "$DEF" \
    -r "$PDK/scripts/check_klayout_view.py"
```

The GUI check expects all 29 physical drawing layers and writes
`build/klayout/<top>.png`. Offscreen rendering was tested; interactive
window display additionally needs a working desktop/WSLg display.

## Current verification scope

The current fixture is written to validate all **300** library cells,
including the expanded gate, adder, enable-flop, and physical-cell variants.
That check must be rerun in a KLayout environment. The following counts came
from the earlier routed PicoRV32 example and also predate the library
expansion:

* The earlier example covered **149** library cells.
* All **14** default vias, including cut dimensions and both metal enclosures.
* All **29** physical layers.
* **7,847** routed component instances, matching the DEF exactly.
* **40,742** routed via instances.
* Actual `.lyt` GUI loading and offscreen image rendering.
