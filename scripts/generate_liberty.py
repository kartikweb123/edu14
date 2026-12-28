import json
from pathlib import Path

from cell_geometry import cell_area_um2

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "libs.ref/edu14_sc/lib"

cells = json.loads(
    (ROOT / "tech/cells.json").read_text()
)["cells"]

corners = json.loads(
    (ROOT / "tech/corners.json").read_text()
)
corner_items = corners["corners"]
abc_excluded_families = set(
    corners.get("abc_exclude_families", [])
)
# Never expose clock infrastructure to technology mapping, even if a corner
# metadata file is edited or replaced.
abc_excluded_families.update({
    "CLKBUF",
    "CLKINV",
    "ICG",
    "ICGT",
})

SLEWS = [0.010, 0.025, 0.050, 0.100, 0.200]
LOADS = [0.001, 0.005, 0.010, 0.025, 0.050]

lines = []


def emit(text="", level=0):
    lines.append("    " * level + text)


def is_clock_device(cell):
    return (
        cell.get("clock_buffer", False)
        or cell.get("clock_inverter", False)
        or cell["kind"] == "clock_gating"
    )


def numbers(values):
    return ", ".join(f"{v:.6f}" for v in values)


def table(name, template, xs, ys, function, level):
    emit(f"{name} ({template}) {{", level)
    emit(f'index_1 ("{numbers(xs)}");', level + 1)
    emit(f'index_2 ("{numbers(ys)}");', level + 1)
    emit("values (", level + 1)

    for i, x in enumerate(xs):
        values = [function(x, y) for y in ys]
        suffix = "," if i < len(xs) - 1 else ""
        emit(f'"{numbers(values)}"{suffix}', level + 2)

    emit(");", level + 1)
    emit("}", level)


def delay_tables(cell, level, corner):
    d = cell["delay_ns"]
    x = cell["strength"]
    clock_device = is_clock_device(cell)
    delay_scale = corner["liberty"]["delay_scale"]
    transition_scale = corner["liberty"]["transition_scale"]

    table(
        "cell_rise",
        "delay_template",
        SLEWS,
        LOADS,
        lambda s, c: delay_scale * (d + 0.15 * s + 1.2 * c / x),
        level,
    )

    table(
        "cell_fall",
        "delay_template",
        SLEWS,
        LOADS,
        lambda s, c: delay_scale * (
            (d if clock_device else 0.9 * d)
            + 0.15 * s
            + 1.2 * c / x
        ),
        level,
    )

    table(
        "rise_transition",
        "delay_template",
        SLEWS,
        LOADS,
        lambda s, c: transition_scale * (
            0.008 + 0.35 * s + 1.5 * c / x
        ),
        level,
    )

    table(
        "fall_transition",
        "delay_template",
        SLEWS,
        LOADS,
        lambda s, c: transition_scale * (
            (0.008 if clock_device else 0.007)
            + 0.35 * s
            + 1.5 * c / x
        ),
        level,
    )


def constraint_tables(base, level, corner):
    scale = corner["liberty"]["constraint_scale"]

    table(
        "rise_constraint",
        "constraint_template",
        SLEWS,
        SLEWS,
        lambda c, d: scale * (base + 0.10 * d + 0.05 * c),
        level,
    )

    table(
        "fall_constraint",
        "constraint_template",
        SLEWS,
        SLEWS,
        lambda c, d: scale * (base + 0.08 * d + 0.05 * c),
        level,
    )


def timing_sense(cell, pin, output):
    family = cell["family"]

    if family in ("INV", "CLKINV"):
        return "negative_unate"

    if family in ("BUF", "CLKBUF"):
        return "positive_unate"

    if family.startswith(("NAND", "NOR", "AOI", "OAI")):
        return "negative_unate"

    if family.startswith(("AND", "OR", "AO22", "OA22")):
        return "positive_unate"

    if family in ("HA", "FA"):
        return "positive_unate" if output == "CO" else "non_unate"

    if family.startswith("MUX"):
        if pin.startswith("A"):
            return "positive_unate"

    return "non_unate"


def input_capacitance(cell, pin, corner):
    strength = cell["strength"]
    scale = corner["liberty"]["input_capacitance_scale"]

    if cell["kind"] != "sequential":
        return 0.002 * strength * scale

    bits = cell["bits"]

    if pin == "CLK":
        return scale * (
            0.004
            * (1 + 0.65 * (bits - 1))
            * (1 + 0.15 * (strength - 1))
        )

    if pin == "SE":
        return 0.002 * bits * scale

    return 0.003 * strength * scale


def base_leakage(cell):
    if is_clock_device(cell):
        return float(cell["strength"])

    inputs = max(1, len(cell["inputs"]))
    return 0.05 * cell["strength"] * (1 + 0.10 * inputs)


def render_library(corner, library_cells, suffix=""):
    global lines
    lines = []

    name = corner["name"]
    voltage = corner["voltage"]
    temperature = corner["temperature_c"]
    emit(f"library (edu14_sc__{name}{suffix}) {{")

    attributes = [
        "technology (cmos);",
        "delay_model : table_lookup;",
        'time_unit : "1ns";',
        'voltage_unit : "1V";',
        'current_unit : "1mA";',
        'pulling_resistance_unit : "1kohm";',
        'leakage_power_unit : "1nW";',
        "capacitive_load_unit (1, pf);",
        "nom_process : 1.0;",
        f"nom_voltage : {voltage:.2f};",
        f"nom_temperature : {temperature};",
        f"voltage_map (VDD, {voltage:.2f});",
        "voltage_map (VSS, 0.0);",
        "input_threshold_pct_rise : 50.0;",
        "input_threshold_pct_fall : 50.0;",
        "output_threshold_pct_rise : 50.0;",
        "output_threshold_pct_fall : 50.0;",
        "slew_lower_threshold_pct_rise : 20.0;",
        "slew_lower_threshold_pct_fall : 20.0;",
        "slew_upper_threshold_pct_rise : 80.0;",
        "slew_upper_threshold_pct_fall : 80.0;",
        "slew_derate_from_library : 1.0;",
        "default_input_pin_cap : 0.002;",
        "default_max_transition : 0.200;",
        "default_max_fanout : 8.0;",
    ]

    for attribute in attributes:
        emit(attribute, 1)

    emit()
    emit(f"operating_conditions ({name}) {{", 1)
    emit("process : 1.0;", 2)
    emit(f"voltage : {voltage:.2f};", 2)
    emit(f"temperature : {temperature};", 2)
    emit("}", 1)
    emit(f"default_operating_conditions : {name};", 1)
    emit()

    emit("lu_table_template (delay_template) {", 1)
    emit("variable_1 : input_net_transition;", 2)
    emit("variable_2 : total_output_net_capacitance;", 2)
    emit(f'index_1 ("{numbers(SLEWS)}");', 2)
    emit(f'index_2 ("{numbers(LOADS)}");', 2)
    emit("}", 1)

    emit("lu_table_template (constraint_template) {", 1)
    emit("variable_1 : related_pin_transition;", 2)
    emit("variable_2 : constrained_pin_transition;", 2)
    emit(f'index_1 ("{numbers(SLEWS)}");', 2)
    emit(f'index_2 ("{numbers(SLEWS)}");', 2)
    emit("}", 1)
    emit()

    count = 0

    for cell in library_cells:
        kind = cell["kind"]

        if kind == "physical":
            continue

        count += 1
        emit(f'cell ({cell["name"]}) {{', 1)
        emit(f"area : {cell_area_um2(cell):.8f};", 2)

        for supply, pg_type in [
            ("VDD", "primary_power"),
            ("VSS", "primary_ground"),
        ]:
            emit(f"pg_pin ({supply}) {{", 2)
            emit(f'voltage_name : "{supply}";', 3)
            emit(f"pg_type : {pg_type};", 3)
            emit("}", 2)

        if cell.get("clock_buffer", False) or cell.get("clock_inverter", False):
            emit("is_clock_cell : true;", 2)

        leakage = (
            base_leakage(cell)
            * corner["liberty"]["leakage_scale"]
        )
        emit(f"cell_leakage_power : {leakage:.6f};", 2)

        if cell.get("dont_use", False):
            emit("dont_use : true;", 2)

        if kind == "clock_gating":
            emit(
                'clock_gating_integrated_cell : "latch_posedge";',
                2,
            )
            enable = cell["enable"]
            if cell["test_enable"]:
                enable += f' | {cell["test_enable"]}'

            emit("latch (IQ, IQN) {", 2)
            emit('enable : "!CLK";', 3)
            emit(f'data_in : "{enable}";', 3)
            emit("}", 2)

        if kind == "sequential":
            for i, data in enumerate(cell["data_pins"]):
                next_state = data

                if cell["scan"]:
                    scan_data = "SI" if i == 0 else f"IQ{i - 1}"
                    next_state = (
                        f"(!SE & {data}) | "
                        f"(SE & {scan_data})"
                    )

                enable = cell.get("enable_pin")
                if enable:
                    next_state = (
                        f"(!{enable} & IQ{i}) | "
                        f"({enable} & {data})"
                    )

                emit(f"ff (IQ{i}, IQN{i}) {{", 2)
                emit('clocked_on : "CLK";', 3)
                emit(f'next_state : "{next_state}";', 3)
                emit("}", 2)

        for pin in cell["inputs"]:
            emit(f"pin ({pin}) {{", 2)
            emit("direction : input;", 3)
            emit('related_power_pin : "VDD";', 3)
            emit('related_ground_pin : "VSS";', 3)

            cap = input_capacitance(cell, pin, corner)
            emit(f"capacitance : {cap:.8f};", 3)

            if pin == cell.get("clock", "CLK"):
                emit("clock : true;", 3)

            if kind == "clock_gating":
                if pin == cell["clock"]:
                    attribute = "clock_gate_clock_pin"
                elif pin == cell["enable"]:
                    attribute = "clock_gate_enable_pin"
                else:
                    attribute = "clock_gate_test_pin"
                emit(f"{attribute} : true;", 3)

            if kind in ("sequential", "clock_gating") and pin != "CLK":
                for timing_type, key in [
                    ("setup_rising", "setup_ns"),
                    ("hold_rising", "hold_ns"),
                ]:
                    emit("timing () {", 3)
                    emit('related_pin : "CLK";', 4)
                    emit(f"timing_type : {timing_type};", 4)
                    constraint_tables(cell[key], 4, corner)
                    emit("}", 3)

            emit("}", 2)

        for i, pin in enumerate(cell["outputs"]):
            emit(f"pin ({pin}) {{", 2)
            emit("direction : output;", 3)
            emit('related_power_pin : "VDD";', 3)
            emit('related_ground_pin : "VSS";', 3)
            emit("max_transition : 0.200;", 3)

            if kind == "clock_gating":
                emit("clock_gate_out_pin : true;", 3)

            if kind == "sequential":
                function = f"IQ{i}"
            else:
                function = cell["functions"][pin]

            emit(f'function : "{function}";', 3)

            if is_clock_device(cell):
                related = cell["clock"]
                energy = (
                    0.001
                    * cell["strength"]
                    * corner["liberty"]["internal_energy_scale"]
                )
                emit("internal_power () {", 3)
                emit(f'related_pin : "{related}";', 4)
                for edge in ("rise", "fall"):
                    emit(f"{edge}_power (scalar) {{", 4)
                    emit(f'values ("{energy:.6f}");', 5)
                    emit("}", 4)
                emit("}", 3)

            emit(
                f"max_capacitance : "
                f'{0.050 * cell["strength"]:.6f};',
                3,
            )

            if kind == "combinational":
                for related in cell["inputs"]:
                    emit("timing () {", 3)
                    emit(f'related_pin : "{related}";', 4)
                    emit("timing_type : combinational;", 4)
                    sense = timing_sense(cell, related, pin)
                    emit(f"timing_sense : {sense};", 4)
                    delay_tables(cell, 4, corner)
                    emit("}", 3)

            elif kind == "clock_gating":
                emit("timing () {", 3)
                emit('related_pin : "CLK";', 4)
                emit("timing_type : combinational;", 4)
                emit("timing_sense : positive_unate;", 4)
                delay_tables(cell, 4, corner)
                emit("}", 3)

            elif kind == "sequential":
                emit("timing () {", 3)
                emit('related_pin : "CLK";', 4)
                emit("timing_type : rising_edge;", 4)
                emit("timing_sense : non_unate;", 4)
                delay_tables(cell, 4, corner)
                emit("}", 3)

            emit("}", 2)

        emit("}", 1)
        emit()

    emit("}")
    return count, "\n".join(lines) + "\n"


OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
logical_cells = [
    cell for cell in cells if cell["kind"] != "physical"
]
abc_cells = [
    cell
    for cell in logical_cells
    if cell["family"] not in abc_excluded_families
]

for corner in corner_items:
    count, text = render_library(corner, logical_cells)
    assert count == len(logical_cells)
    output = OUTPUT_DIR / f"edu14_sc__{corner['name']}.lib"
    output.write_text(text)
    print(f"Generated {count} Liberty cells: {output}")

    abc_count, abc_text = render_library(
        corner,
        abc_cells,
        suffix="__abc",
    )
    assert abc_count == len(abc_cells)
    abc_output = (
        OUTPUT_DIR
        / f"edu14_sc__{corner['name']}__abc.lib"
    )
    abc_output.write_text(abc_text)
    print(f"Generated {abc_count} ABC-safe cells: {abc_output}")

print("EDU14 LIBERTY GENERATION PASS")
