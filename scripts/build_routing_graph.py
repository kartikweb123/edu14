#!/usr/bin/env python3

import json
import os

from pathlib import Path
from collections import defaultdict
from bisect import bisect_left, bisect_right


DESIGN = os.environ.get("EDU14_DESIGN", "inverter")

INPUT = Path(f"build/{DESIGN}_terminal_map.json")
OUTPUT = Path(f"build/{DESIGN}_routing_graph.json")


class UnionFind:

    def __init__(self, items):
        self.parent = {item: item for item in items}

    def find(self, item):
        while self.parent[item] != item:
            self.parent[item] = self.parent[
                self.parent[item]
            ]

            item = self.parent[item]

        return item

    def union(self, a, b):
        a = self.find(a)
        b = self.find(b)

        if a != b:
            self.parent[max(a, b)] = min(a, b)

    def component_count(self):
        return len({
            self.find(item)
            for item in self.parent
        })


def build_graph(net):
    horizontal = defaultdict(list)
    vertical = defaultdict(list)

    h_splits = defaultdict(set)
    v_splits = defaultdict(set)

    # ----------------------------------------
    # Index wire segments
    # ----------------------------------------

    for segment in net["segments"]:
        layer = segment["layer"]

        x1, y1 = segment["start"]
        x2, y2 = segment["end"]

        if y1 == y2:
            key = (layer, y1)

            lo, hi = sorted((x1, x2))

            horizontal[key].append((lo, hi, segment["width_dbu"]))
            h_splits[key].update((lo, hi))

        elif x1 == x2:
            key = (layer, x1)

            lo, hi = sorted((y1, y2))

            vertical[key].append((lo, hi, segment["width_dbu"]))
            v_splits[key].update((lo, hi))

        else:
            raise RuntimeError("Non-Manhattan segment")

    # ----------------------------------------
    # Find same-layer wire intersections
    # ----------------------------------------

    vertical_by_layer = defaultdict(list)

    for layer, x in vertical:
        vertical_by_layer[layer].append(x)

    for xs in vertical_by_layer.values():
        xs.sort()

    for (layer, y), intervals in horizontal.items():
        xs = vertical_by_layer[layer]

        for lo, hi, width in sorted(intervals, key=lambda i: -i[2]):
            start = bisect_left(xs, lo)
            end = bisect_right(xs, hi)

            for x in xs[start:end]:
                for bottom, top, _ in vertical[(layer, x)]:
                    if bottom <= y <= top:
                        h_splits[(layer, y)].add(x)
                        v_splits[(layer, x)].add(y)

    # ----------------------------------------
    # Add via and terminal split points
    # ----------------------------------------

    def add_split(node):
        layer, x, y = node

        if (layer, y) in horizontal:
            h_splits[(layer, y)].add(x)

        if (layer, x) in vertical:
            v_splits[(layer, x)].add(y)

    for via in net["vias"]:
        x, y = via["point"]

        add_split((via["bottom_layer"], x, y))
        add_split((via["top_layer"], x, y))

    for terminal in net["terminals"]:
        for node in terminal["routing_nodes"]:
            add_split(tuple(node))

    # ----------------------------------------
    # Generate unique wire edges
    # ----------------------------------------

    nodes = set()
    edges = []

    seen = set()

    def add_edge(a, b, edge_type, **attributes):
        if a == b:
            return

        a, b = sorted((a, b))

        key = (
            edge_type,
            a,
            b,
            attributes.get("name"),
        )

        if key in seen:
            return

        seen.add(key)

        nodes.update((a, b))

        edges.append({
            "type": edge_type,
            "start": list(a),
            "end": list(b),
            **attributes,
        })

    for (layer, y), intervals in horizontal.items():
        points = sorted(h_splits[(layer, y)])

        for lo, hi, width in sorted(intervals, key=lambda i: -i[2]):
            first = bisect_left(points, lo)
            last = bisect_right(points, hi)

            selected = points[first:last]

            for a, b in zip(selected, selected[1:]):
                add_edge(
                    (layer, a, y),
                    (layer, b, y),
                    "wire",
                    layer=layer,
                    length_dbu=b - a,
                    width_dbu=width,
                )

    for (layer, x), intervals in vertical.items():
        points = sorted(v_splits[(layer, x)])

        for lo, hi, width in sorted(intervals, key=lambda i: -i[2]):
            first = bisect_left(points, lo)
            last = bisect_right(points, hi)

            selected = points[first:last]

            for a, b in zip(selected, selected[1:]):
                add_edge(
                    (layer, x, a),
                    (layer, x, b),
                    "wire",
                    layer=layer,
                    length_dbu=b - a,
                    width_dbu=width,
                )

    # ----------------------------------------
    # Generate via edges
    # ----------------------------------------

    for via in net["vias"]:
        x, y = via["point"]

        add_edge(
            (via["bottom_layer"], x, y),
            (via["top_layer"], x, y),
            "via",
            name=via["name"],
        )

    # ----------------------------------------
    # Validate electrical connectivity
    # ----------------------------------------

    if not nodes:
        raise RuntimeError(
            f"Empty routing graph: {net['name']}"
        )

    uf = UnionFind(nodes)

    for edge in edges:
        uf.union(
            tuple(edge["start"]),
            tuple(edge["end"]),
        )

    raw_components = uf.component_count()

    # Model each abstract terminal as equipotential.
    for terminal in net["terminals"]:
        mapped = [
            tuple(node)
            for node in terminal["routing_nodes"]
        ]

        if not mapped:
            raise RuntimeError(
                f"Unmapped terminal: {net['name']}"
            )

        for node in mapped:
            if node not in nodes:
                raise RuntimeError(
                    f"Missing graph node: "
                    f"{net['name']} {node}"
                )

        for node in mapped[1:]:
            uf.union(mapped[0], node)

    components = uf.component_count()

    if components != 1:
        raise RuntimeError(
            f"Disconnected net: {net['name']}, "
            f"components={components}"
        )

    return {
        "name": net["name"],
        "signal_type": net["signal_type"],
        "nodes": [list(node) for node in sorted(nodes)],
        "edges": edges,
        "terminals": net["terminals"],
        "raw_component_count": raw_components,
        "component_count": components,
    }


def main():
    data = json.loads(INPUT.read_text())

    result = {
        "design": data["design"],
        "dbu_per_micron": data["dbu_per_micron"],
        "nets": [],
    }

    for net in data["nets"]:
        result["nets"].append(build_graph(net))

    nets = result["nets"]

    node_count = sum(
        len(net["nodes"]) for net in nets
    )

    wire_count = sum(
        edge["type"] == "wire"
        for net in nets
        for edge in net["edges"]
    )

    via_count = sum(
        edge["type"] == "via"
        for net in nets
        for edge in net["edges"]
    )

    length = sum(
        edge["length_dbu"]
        for net in nets
        for edge in net["edges"]
        if edge["type"] == "wire"
    ) / data["dbu_per_micron"]

    pin_connected_nets = sum(
        net["raw_component_count"] > 1
        for net in nets
    )

    OUTPUT.write_text(
        json.dumps(result, indent=2) + "\n"
    )

    print("\n=== ROUTING GRAPH SUMMARY ===")

    print("Design:", result["design"])
    print("Nets:", len(nets))
    print("Electrical nodes:", node_count)
    print("Wire edges:", wire_count)
    print("Via edges:", via_count)
    print(f"Total wire length: {length:.3f} um")
    print("Nets connected through pins:", pin_connected_nets)
    print("Disconnected nets: 0")

    print("Output:", OUTPUT)

    print("\nEDU14 ROUTING GRAPH VALIDATION PASSED")


if __name__ == "__main__":
    main()
