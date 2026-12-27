#!/usr/bin/env python3

import json
import math
import os
import re

from pathlib import Path
from collections import defaultdict

from build_routing_graph import UnionFind


DESIGN = os.environ.get("EDU14_DESIGN", "inverter")
CORNER = os.environ.get("EDU14_CORNER", "tt_025C_0v80")

INPUT = Path(f"build/{DESIGN}_routing_graph.json")
OUTPUT = Path(f"build/{DESIGN}_rc.json")

RC_MODEL = Path(f"tech/rc_{CORNER}.json")


def wire_rc(edge, model, dbu):
    layer = edge["layer"]

    if layer not in model["layers"]:
        raise RuntimeError(
            f"Missing RC model for {layer}"
        )

    values = model["layers"][layer]

    length = edge["length_dbu"] / dbu

    width = (
        edge["width_dbu"] / dbu
        if "width_dbu" in edge
        else values["width_nm"] / 1000.0
    )

    if length <= 0 or width <= 0:
        raise RuntimeError("Invalid wire geometry")

    resistance = (
        values["sheet_resistance_ohm_sq"]
        * length / width
    )

    capacitance = (
        values["area_capacitance_pf_per_um2"]
        * width * length
        + 2.0
        * values["edge_capacitance_pf_per_um"]
        * length
    )

    return resistance, capacitance, length


def via_rc(edge, model):
    name = edge["name"]

    match = re.fullmatch(
        r"VIA([1-9]|1[0-4])_DEFAULT",
        name,
    )

    if match is None:
        raise RuntimeError(
            f"Unsupported via geometry: {name}"
        )

    index = int(match.group(1))

    cut_layer = f"via{index}"

    expected_layers = {
        f"met{index}",
        f"met{index + 1}",
    }

    actual_layers = {
        edge["start"][0],
        edge["end"][0],
    }

    if actual_layers != expected_layers:
        raise RuntimeError(
            f"Invalid via connectivity: {name}"
        )

    values = model["vias"][cut_layer]

    return (
        values["resistance_ohm"],
        values["capacitance_pf"],
    )


def extract_net(net, model, dbu):
    if net["component_count"] != 1:
        raise RuntimeError(
            f"Disconnected net: {net['name']}"
        )

    original_nodes = [
        tuple(node) for node in net["nodes"]
    ]

    # ----------------------------------------
    # Contract multiple-access-point pins
    # ----------------------------------------

    uf = UnionFind(original_nodes)

    for terminal in net["terminals"]:
        mapped = [
            tuple(node)
            for node in terminal["routing_nodes"]
        ]

        if not mapped:
            raise RuntimeError(
                f"Missing terminal in {net['name']}"
            )

        for node in mapped[1:]:
            uf.union(mapped[0], node)

    representatives = sorted({
        uf.find(node)
        for node in original_nodes
    })

    electrical_ids = {
        node: index

        for index, node in enumerate(
            representatives,
            start=1,
        )
    }

    node_ids = {
        node: electrical_ids[uf.find(node)]
        for node in original_nodes
    }

    capacitances = defaultdict(float)
    resistors = []

    wire_length = 0.0
    wire_resistance = 0.0
    via_resistance = 0.0

    contracted_edges = 0

    # ----------------------------------------
    # Calculate parasitics for every edge
    # ----------------------------------------

    for edge in net["edges"]:
        a = node_ids[tuple(edge["start"])]
        b = node_ids[tuple(edge["end"])]

        if edge["type"] == "wire":
            resistance, capacitance, length = wire_rc(
                edge, model, dbu
            )

            wire_length += length
            wire_resistance += resistance

        elif edge["type"] == "via":
            resistance, capacitance = via_rc(
                edge, model
            )

            via_resistance += resistance

        else:
            raise RuntimeError(
                f"Unsupported edge: {edge['type']}"
            )

        if not math.isfinite(resistance) or resistance <= 0:
            raise RuntimeError("Invalid resistance")

        if not math.isfinite(capacitance) or capacitance < 0:
            raise RuntimeError("Invalid capacitance")

        # Distributed PI model.
        capacitances[a] += capacitance / 2.0
        capacitances[b] += capacitance / 2.0

        # Remove resistors shorted by ideal pin contraction.
        # Their capacitance is preserved.
        if a == b:
            contracted_edges += 1
            continue

        resistors.append({
            "start": a,
            "end": b,
            "resistance_ohm": resistance,
            "type": edge["type"],
        })

    # ----------------------------------------
    # Connect logical terminals
    # ----------------------------------------

    terminals = []

    for terminal in net["terminals"]:
        mapped = terminal["routing_nodes"]

        ids = {
            node_ids[tuple(node)]
            for node in mapped
        }

        if len(ids) != 1:
            raise RuntimeError(
                f"Terminal contraction failed: {net['name']}"
            )

        terminals.append({
            **terminal,
            "node_id": next(iter(ids)),
        })

    # ----------------------------------------
    # Validate final RC network
    # ----------------------------------------

    uf_rc = UnionFind(electrical_ids.values())

    for resistor in resistors:
        uf_rc.union(
            resistor["start"],
            resistor["end"],
        )

    if uf_rc.component_count() != 1:
        raise RuntimeError(
            f"Disconnected RC network: {net['name']}"
        )

    return {
        "name": net["name"],

        "signal_type": net["signal_type"],

        "nodes": [
            {
                "id": index,
                "layer": node[0],
                "x": node[1],
                "y": node[2],
                "capacitance_pf": capacitances[index],
            }

            for node, index in electrical_ids.items()
        ],

        "resistors": resistors,

        "terminals": terminals,

        "statistics": {
            "wire_length_um": wire_length,
            "wire_resistance_sum_ohm": wire_resistance,
            "via_resistance_sum_ohm": via_resistance,
            "total_capacitance_pf": sum(
                capacitances.values()
            ),
            "contracted_edges": contracted_edges,
            "contracted_nodes": (
                len(original_nodes)
                - len(representatives)
            ),
        },
    }


def main():
    data = json.loads(INPUT.read_text())
    model = json.loads(RC_MODEL.read_text())

    dbu = data["dbu_per_micron"]

    units = {
        key: str(value).lower()
        for key, value in model["units"].items()
    }

    expected_units = {
        "length": "um",
        "resistance": "ohm",
        "capacitance": "pf",
    }

    for key, value in expected_units.items():
        if units.get(key) != value:
            raise RuntimeError(
                f"Unexpected RC unit: {key}"
            )

    result = {
        "design": data["design"],
        "corner": model["corner"],
        "pvt": model["pvt"],
        "wire_scaling": model["wire_scaling"],
        "dbu_per_micron": dbu,
        "units": expected_units,
        "nets": [],
    }

    for net in data["nets"]:
        result["nets"].append(
            extract_net(net, model, dbu)
        )

    nets = result["nets"]

    def sum_stat(key):
        return sum(
            net["statistics"][key]
            for net in nets
        )

    total_nodes = sum(
        len(net["nodes"]) for net in nets
    )

    total_resistors = sum(
        len(net["resistors"]) for net in nets
    )

    OUTPUT.write_text(
        json.dumps(result, indent=2) + "\n"
    )

    print("\n=== RC EXTRACTION SUMMARY ===")

    print("Design:", result["design"])
    print("Corner:", result["corner"])
    print("Nets:", len(nets))

    print("Electrical nodes:", total_nodes)
    print("Resistors:", total_resistors)

    print(
        f"Wire length: "
        f"{sum_stat('wire_length_um'):.3f} um"
    )

    print(
        f"Wire resistance sum: "
        f"{sum_stat('wire_resistance_sum_ohm'):.3f} ohm"
    )

    print(
        f"Via resistance sum: "
        f"{sum_stat('via_resistance_sum_ohm'):.3f} ohm"
    )

    print(
        f"Total capacitance: "
        f"{sum_stat('total_capacitance_pf'):.6f} pF"
    )

    print(
        "Contracted nodes:",
        sum_stat("contracted_nodes"),
    )

    print(
        "Contracted edges:",
        sum_stat("contracted_edges"),
    )

    print("Output:", OUTPUT)

    print("\nEDU14 RC EXTRACTION COMPLETED")


if __name__ == "__main__":
    main()
