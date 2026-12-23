#!/usr/bin/env python3

import json
import math
import os

from pathlib import Path
from datetime import datetime
from collections import defaultdict


DESIGN = os.environ.get("EDU14_DESIGN", "inverter")

INPUT = Path(f"build/{DESIGN}_rc.json")

OUTPUT = Path(
    os.environ.get(
        "EDU14_SPEF",
        f"build/{DESIGN}.spef",
    )
)

DIRECTION = {
    "INPUT": "I",
    "OUTPUT": "O",
    "INOUT": "B",
    "FEEDTHRU": "B",
}

IDEAL_CONNECTION_RESISTANCE = 1e-6


class SpefWriter:

    def __init__(self, data):
        self.data = data
        self.name_map = {}

        self.alias_count = 0

    def register_name(self, name):
        if not name or any(c.isspace() for c in name):
            raise RuntimeError(
                f"Unsupported SPEF name: {name!r}"
            )

        if name not in self.name_map:
            self.name_map[name] = len(self.name_map) + 1

    def ref(self, name):
        return f"*{self.name_map[name]}"

    def build_name_map(self):
        for net in self.data["nets"]:
            self.register_name(net["name"])

            for terminal in net["terminals"]:
                if terminal["type"] == "instance":
                    self.register_name(
                        terminal["instance"]
                    )

                elif terminal["type"] == "port":
                    self.register_name(
                        terminal["pin"]
                    )

                else:
                    raise RuntimeError(
                        "Unsupported terminal type"
                    )

    def terminal_ref(self, terminal):
        if terminal["type"] == "port":
            return self.ref(terminal["pin"])

        instance = self.ref(terminal["instance"])

        return f"{instance}:{terminal['pin']}"

    def write_header(self, f):
        date = datetime.now().isoformat(
            timespec="seconds"
        )

        f.write(
            '*SPEF "IEEE 1481-1998"\n'
            f'*DESIGN "{self.data["design"]}"\n'
            f'*DATE "{date}"\n'
            '*VENDOR "edu14"\n'
            '*PROGRAM "edu14 RC Extractor"\n'
            '*VERSION "2.0"\n'
            '*DESIGN_FLOW "NAME_SCOPE LOCAL" '
            '"PIN_CAP NONE"\n'
            '*DIVIDER /\n'
            '*DELIMITER :\n'
            '*BUS_DELIMITER [ ]\n'
            '*T_UNIT 1 NS\n'
            '*C_UNIT 1 PF\n'
            '*R_UNIT 1 OHM\n'
            '*L_UNIT 1 HENRY\n\n'
        )

    def write_name_map(self, f):
        f.write("*NAME_MAP\n")

        for name, index in self.name_map.items():
            f.write(f"*{index} {name}\n")

        f.write("\n")

    def write_ports(self, f):
        ports = {}

        for net in self.data["nets"]:
            for terminal in net["terminals"]:
                if terminal["type"] != "port":
                    continue

                name = terminal["pin"]

                direction = DIRECTION[
                    terminal["direction"]
                ]

                ports[name] = direction

        if not ports:
            return

        f.write("*PORTS\n")

        for name, direction in sorted(ports.items()):
            f.write(
                f"{self.ref(name)} {direction}\n"
            )

        f.write("\n")

    def node_references(self, net):
        terminals_by_node = defaultdict(list)

        for terminal in net["terminals"]:
            terminals_by_node[
                terminal["node_id"]
            ].append(terminal)

        references = {}
        aliases = []

        net_ref = self.ref(net["name"])

        for node in net["nodes"]:
            index = node["id"]

            terminals = terminals_by_node[index]

            if not terminals:
                references[index] = (
                    f"{net_ref}:{index}"
                )

                continue

            # Prefer an electrical driver as the
            # canonical reference when one exists.
            def priority(terminal):
                driver = (
                    (
                        terminal["type"] == "port"
                        and terminal["direction"] == "INPUT"
                    )
                    or (
                        terminal["type"] == "instance"
                        and terminal["direction"] == "OUTPUT"
                    )
                )

                return (
                    not driver,
                    self.terminal_ref(terminal),
                )

            terminals.sort(key=priority)

            canonical = self.terminal_ref(terminals[0])

            references[index] = canonical

            # Represent additional logical pins on the
            # same electrical node using tiny resistors.
            for terminal in terminals[1:]:
                alias = self.terminal_ref(terminal)

                if alias != canonical:
                    aliases.append((canonical, alias))
                    self.alias_count += 1

        return references, aliases

    def write_net(self, f, net):
        net_ref = self.ref(net["name"])

        total_capacitance = math.fsum(
            node["capacitance_pf"]
            for node in net["nodes"]
        )

        references, aliases = self.node_references(net)

        f.write(
            f"*D_NET {net_ref} "
            f"{total_capacitance:.12g}\n"
        )

        # ----------------------------------------
        # Logical connections
        # ----------------------------------------

        f.write("*CONN\n")

        for terminal in net["terminals"]:
            prefix = (
                "*P"
                if terminal["type"] == "port"
                else "*I"
            )

            reference = self.terminal_ref(terminal)

            direction = DIRECTION[
                terminal["direction"]
            ]

            f.write(
                f"{prefix} {reference} {direction}\n"
            )

        # ----------------------------------------
        # Ground capacitances
        # ----------------------------------------

        f.write("*CAP\n")

        for index, node in enumerate(
            net["nodes"], start=1
        ):
            reference = references[node["id"]]

            capacitance = node["capacitance_pf"]

            f.write(
                f"{index} {reference} "
                f"{capacitance:.12g}\n"
            )

        # ----------------------------------------
        # Resistors
        # ----------------------------------------

        if net["resistors"] or aliases:
            f.write("*RES\n")

        index = 1

        for resistor in net["resistors"]:
            start = references[resistor["start"]]
            end = references[resistor["end"]]

            resistance = resistor["resistance_ohm"]

            f.write(
                f"{index} {start} {end} "
                f"{resistance:.12g}\n"
            )

            index += 1

        for start, end in aliases:
            f.write(
                f"{index} {start} {end} "
                f"{IDEAL_CONNECTION_RESISTANCE:.12g}\n"
            )

            index += 1

        f.write("*END\n\n")

    def write(self, path):
        self.build_name_map()

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary = path.with_suffix(".spef.tmp")

        with temporary.open("w") as f:
            self.write_header(f)
            self.write_name_map(f)
            self.write_ports(f)

            for net in self.data["nets"]:
                self.write_net(f, net)

        temporary.replace(path)


def main():
    data = json.loads(INPUT.read_text())

    expected_units = {
        "length": "um",
        "resistance": "ohm",
        "capacitance": "pf",
    }

    if data["units"] != expected_units:
        raise RuntimeError("Unexpected RC units")

    if not data["nets"]:
        raise RuntimeError("No extracted nets")

    writer = SpefWriter(data)

    writer.write(OUTPUT)

    print("\n=== SPEF GENERATION SUMMARY ===")

    print("Design:", data["design"])
    print("Corner:", data["corner"])
    print("Nets:", len(data["nets"]))
    print("Name map entries:", len(writer.name_map))
    print("Ideal pin aliases:", writer.alias_count)
    print("File size:", OUTPUT.stat().st_size, "bytes")
    print("Output:", OUTPUT)

    print("\nEDU14 SPEF GENERATION COMPLETED")


if __name__ == "__main__":
    main()
