#!/usr/bin/env python3

import json
import os

from pathlib import Path

import odb


DESIGN = os.environ.get("EDU14_DESIGN", "inverter")

INPUT = Path(
    os.environ.get(
        "EDU14_ODB",
        f"build/{DESIGN}_routed.odb",
    )
)

OUTPUT = Path(f"build/{DESIGN}_geometry.json")


def point_xy(point):
    if isinstance(point, (list, tuple)):
        return int(point[0]), int(point[1])

    if hasattr(point, "getX"):
        return point.getX(), point.getY()

    return point.x(), point.y()


def transform_point(x, y, orient, dx, dy):
    transforms = {
        "R0":    (x, y),
        "R90":   (-y, x),
        "R180":  (-x, -y),
        "R270":  (y, -x),
        "MX":    (x, -y),
        "MY":    (-x, y),
        "MXR90": (y, x),
        "MYR90": (-y, -x),
    }

    if orient not in transforms:
        raise RuntimeError(
            f"Unsupported orientation: {orient}"
        )

    tx, ty = transforms[orient]

    return tx + dx, ty + dy


def rectangle(box, transform=None):
    x1 = box.xMin()
    y1 = box.yMin()
    x2 = box.xMax()
    y2 = box.yMax()

    if transform is not None:
        orient = str(transform.getOrient())
        dx, dy = point_xy(transform.getOffset())

        corners = [
            transform_point(x, y, orient, dx, dy)
            for x, y in [
                (x1, y1),
                (x1, y2),
                (x2, y1),
                (x2, y2),
            ]
        ]

        x1 = min(p[0] for p in corners)
        y1 = min(p[1] for p in corners)

        x2 = max(p[0] for p in corners)
        y2 = max(p[1] for p in corners)

    return {
        "layer": box.getTechLayer().getName(),
        "rect": [x1, y1, x2, y2],
    }


def extract_iterm(iterm):
    inst = iterm.getInst()
    mterm = iterm.getMTerm()

    transform = inst.getTransform()
    rectangles = []

    for mpin in mterm.getMPins():
        for box in mpin.getGeometry():
            if box.getTechLayer() is not None:
                rectangles.append(
                    rectangle(box, transform)
                )

    return {
        "type": "instance",
        "instance": inst.getName(),
        "pin": mterm.getName(),
        "direction": str(mterm.getIoType()),
        "rectangles": rectangles,
    }


def extract_bterm(bterm):
    rectangles = []

    for bpin in bterm.getBPins():
        for box in bpin.getBoxes():
            if box.getTechLayer() is not None:
                rectangles.append(rectangle(box))

    return {
        "type": "port",
        "pin": bterm.getName(),
        "direction": str(bterm.getIoType()),
        "rectangles": rectangles,
    }


def extract_net(net, terminals):
    decoder = odb.dbWireDecoder()

    wire = net.getWire()

    decoder.begin(wire)

    layer = None
    previous = None
    width_dbu = None
    ndr = None

    segments = []
    vias = []
    patch_count = 0

    while True:
        opcode = decoder.next()

        if opcode == decoder.END_DECODE:
            break

        if opcode == decoder.PATH:
            tech_layer = decoder.getLayer()
            layer = tech_layer.getName()
            width_dbu = tech_layer.getWidth()
            ndr = None
            previous = None

        elif opcode in (
            decoder.POINT,
            decoder.POINT_EXT,
        ):
            point = tuple(decoder.getPoint())

            if previous is not None:
                x1, y1 = previous
                x2, y2 = point

                if x1 != x2 and y1 != y2:
                    raise RuntimeError(
                        f"Non-Manhattan wire: {net.getName()}"
                    )

                length = abs(x2 - x1) + abs(y2 - y1)

                if length > 0:
                    segments.append({
                        "layer": layer,
                        "start": list(previous),
                        "end": list(point),
                        "length_dbu": length,
                        "width_dbu": width_dbu,
                    })

            previous = point

        elif opcode in (
            decoder.TECH_VIA,
            decoder.VIA,
        ):
            if previous is None:
                raise RuntimeError(
                    f"Via without coordinate: {net.getName()}"
                )

            via = (
                decoder.getTechVia()
                if opcode == decoder.TECH_VIA
                else decoder.getVia()
            )

            bottom = via.getBottomLayer().getName()
            top = via.getTopLayer().getName()

            vias.append({
                "name": via.getName(),
                "point": list(previous),
                "bottom_layer": bottom,
                "top_layer": top,
            })

            if layer == bottom:
                tech_layer = via.getTopLayer()

            elif layer == top:
                tech_layer = via.getBottomLayer()

            else:
                raise RuntimeError(
                    f"Invalid via transition: {net.getName()}"
                )

            layer = tech_layer.getName()
            width_dbu = tech_layer.getWidth()

            if ndr is not None:
                layer_rule = ndr.getLayerRule(tech_layer)

                if layer_rule is not None:
                    width_dbu = layer_rule.getWidth()

        elif opcode in (
            decoder.ITERM,
            decoder.BTERM,
        ):
            pass

        elif opcode == decoder.RULE:
            rule = decoder.getRule()

            if rule is None:
                raise RuntimeError("Missing routing rule")

            if rule.getLayer().getName() != layer:
                raise RuntimeError("Routing rule layer mismatch")

            width_dbu = rule.getWidth()
            ndr = rule.getNonDefaultRule()

            if width_dbu <= 0:
                raise RuntimeError("Invalid NDR width")

        elif opcode == decoder.RECT:
            patch_count += 1

        else:
            raise RuntimeError(
                f"Unsupported wire opcode {opcode} "
                f"in net {net.getName()}"
            )

    return {
        "name": net.getName(),
        "signal_type": str(net.getSigType()),
        "segments": segments,
        "vias": vias,
        "terminals": terminals,
        "patch_count": patch_count,
    }


def main():
    if not INPUT.is_file():
        raise FileNotFoundError(INPUT)

    db = odb.dbDatabase.create()

    odb.read_db(db, str(INPUT))

    block = db.getChip().getBlock()

    dbu = block.getDbUnitsPerMicron()

    result = {
        "design": block.getName(),
        "dbu_per_micron": dbu,
        "nets": [],
    }

    skipped_power = 0
    skipped_unloaded = 0

    for net in block.getNets():
        signal_type = str(net.getSigType())

        if signal_type in ("POWER", "GROUND"):
            skipped_power += 1
            continue

        iterms = list(net.getITerms())
        bterms = list(net.getBTerms())

        if net.getWire() is None:
            if len(iterms) + len(bterms) <= 1:
                skipped_unloaded += 1
                continue

            raise RuntimeError(
                f"Missing wire: {net.getName()}"
            )

        terminals = [
            extract_iterm(t) for t in iterms
        ] + [
            extract_bterm(t) for t in bterms
        ]

        for terminal in terminals:
            if not terminal["rectangles"]:
                raise RuntimeError(
                    f"Missing terminal geometry: {terminal}"
                )

        result["nets"].append(
            extract_net(net, terminals)
        )

    nets = result["nets"]

    segment_count = sum(
        len(n["segments"]) for n in nets
    )

    via_count = sum(
        len(n["vias"]) for n in nets
    )

    terminal_count = sum(
        len(n["terminals"]) for n in nets
    )

    length = sum(
        s["length_dbu"]
        for n in nets
        for s in n["segments"]
    ) / dbu

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(result, indent=2) + "\n"
    )

    print("\n=== GEOMETRY EXTRACTION SUMMARY ===")

    print("Design:", block.getName())
    print("DBU per micron:", dbu)
    print("Extracted nets:", len(nets))
    print("Wire segments:", segment_count)
    print("Vias:", via_count)
    print("Terminals:", terminal_count)
    print(f"Wire length: {length:.3f} um")
    print("Skipped power nets:", skipped_power)
    print("Skipped unloaded nets:", skipped_unloaded)
    print("Output:", OUTPUT)

    print("\nEDU14 GEOMETRY EXTRACTION COMPLETED")


if __name__ == "__main__":
    main()
