#!/usr/bin/env python3

import json
import os

from pathlib import Path
from collections import defaultdict, Counter


DESIGN = os.environ.get("EDU14_DESIGN", "inverter")

INPUT = Path(f"build/{DESIGN}_geometry.json")
OUTPUT = Path(f"build/{DESIGN}_terminal_map.json")


def inside(point, rect):
    x, y = point
    x1, y1, x2, y2 = rect

    return x1 <= x <= x2 and y1 <= y <= y2


def segment_intersections(segment, rect):
    x1, y1 = segment["start"]
    x2, y2 = segment["end"]

    rx1, ry1, rx2, ry2 = rect

    # Horizontal wire.
    if y1 == y2:
        if not ry1 <= y1 <= ry2:
            return []

        left = max(min(x1, x2), rx1)
        right = min(max(x1, x2), rx2)

        if left > right:
            return []

        return [(left, y1), (right, y1)]

    # Vertical wire.
    if x1 == x2:
        if not rx1 <= x1 <= rx2:
            return []

        bottom = max(min(y1, y2), ry1)
        top = min(max(y1, y2), ry2)

        if bottom > top:
            return []

        return [(x1, bottom), (x1, top)]

    raise RuntimeError("Non-Manhattan segment")


def index_geometry(net):
    segments = defaultdict(list)
    via_points = defaultdict(set)

    for segment in net["segments"]:
        segments[segment["layer"]].append(segment)

    for via in net["vias"]:
        point = tuple(via["point"])

        via_points[via["bottom_layer"]].add(point)
        via_points[via["top_layer"]].add(point)

    return segments, via_points


def map_terminal(terminal, segments, via_points):
    matches = set()

    for geometry in terminal["rectangles"]:
        layer = geometry["layer"]
        rect = geometry["rect"]

        # Match routing segments intersecting the pin.
        for segment in segments[layer]:
            for x, y in segment_intersections(
                segment, rect
            ):
                matches.add((layer, x, y))

        # Match via centers within the pin rectangle.
        for point in via_points[layer]:
            if inside(point, rect):
                matches.add((layer, *point))

    return sorted(matches)


def terminal_name(terminal):
    if terminal["type"] == "port":
        return terminal["pin"]

    return (
        f"{terminal['instance']}/"
        f"{terminal['pin']}"
    )


def main():
    data = json.loads(INPUT.read_text())

    statistics = Counter()
    missing = []

    for net in data["nets"]:
        segments, via_points = index_geometry(net)

        for terminal in net["terminals"]:
            matches = map_terminal(
                terminal,
                segments,
                via_points,
            )

            terminal["routing_nodes"] = [
                list(node) for node in matches
            ]

            statistics[len(matches)] += 1

            if not matches:
                missing.append({
                    "net": net["name"],
                    "terminal": terminal_name(terminal),
                    "rectangles": terminal["rectangles"],
                })

    total = sum(statistics.values())
    unmapped = statistics[0]
    mapped = total - unmapped

    multiple = sum(
        count
        for nodes, count in statistics.items()
        if nodes > 1
    )

    print("\n=== TERMINAL MAPPING SUMMARY ===")

    print("Nets:", len(data["nets"]))
    print("Total terminals:", total)
    print("Mapped terminals:", mapped)
    print("Unmapped terminals:", unmapped)
    print("Multiple-node terminals:", multiple)

    coverage = (
        mapped / total * 100 if total else 0
    )

    print(f"Mapping coverage: {coverage:.2f}%")

    print("\n=== ACCESS POINT DISTRIBUTION ===")

    for nodes, count in sorted(statistics.items()):
        print(f"{nodes} routing nodes: {count} terminals")

    if missing:
        print("\n=== UNMAPPED TERMINALS ===")

        for terminal in missing[:10]:
            print(json.dumps(terminal, indent=2))

        raise RuntimeError(
            f"{len(missing)} unmapped terminals"
        )

    OUTPUT.write_text(
        json.dumps(data, indent=2) + "\n"
    )

    print("\nOutput:", OUTPUT)

    print("EDU14 TERMINAL MAPPING PASSED")


if __name__ == "__main__":
    main()
