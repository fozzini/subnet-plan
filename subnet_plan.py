"""Split a network into subnets from a list of needs, and print the addressing plan."""
import argparse
import csv
import ipaddress
import math
import sys


def plan(network, needs, vlan=None):
    """needs: {name: number of devices}. The largest subnets are placed first.

    With `vlan`, the subnets get the VLAN numbers vlan, vlan + 10, vlan + 20...
    """
    net = ipaddress.ip_network(network)
    if net.version != 4:
        raise ValueError("IPv4 only")
    position, rows = int(net.network_address), []
    for name, devices in sorted(needs.items(), key=lambda n: -n[1]):
        if devices < 1:
            raise ValueError(f"{name}: at least one device is needed")
        # + network address, broadcast address and gateway
        bits = max(2, math.ceil(math.log2(devices + 3)))
        size = 1 << bits
        if bits > 32 or position + size > int(net.broadcast_address) + 1:
            raise ValueError(f"{network} is too small: no room left for {name}")
        sub = ipaddress.ip_network((position, 32 - bits))
        first = sub.network_address + 1
        rows.append({"name": name, "subnet": str(sub), "mask": str(sub.netmask), "gateway": str(first),
                     "first": str(first + 1), "last": str(sub.broadcast_address - 1), "free": size - 3 - devices})
        if vlan is not None:
            rows[-1]["vlan"] = vlan + 10 * (len(rows) - 1)
            if not 1 <= rows[-1]["vlan"] <= 4094:
                raise ValueError("VLAN numbers go from 1 to 4094")
        position += size
    return rows


def netplan(rows, interface):
    """Netplan file that makes an Ubuntu machine the gateway of each VLAN."""
    lines = ["network:", "  version: 2", "  ethernets:", f"    {interface}: {{}}", "  vlans:"]
    for r in rows:
        prefix = r["subnet"].split("/")[1]
        lines += [f"    vlan{r['vlan']}:  # {r['name']}", f"      id: {r['vlan']}", f"      link: {interface}",
                  f"      addresses: [{r['gateway']}/{prefix}]"]
    return "\n".join(lines) + "\n"


def parse_need(text):
    name, _, count = text.rpartition("=")
    if not name or not count.isdigit():
        raise argparse.ArgumentTypeError(f"{text!r}: write name=number, for example office=40")
    return name, int(count)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("network", help="for example 192.168.10.0/24")
    p.add_argument("needs", nargs="+", type=parse_need, metavar="name=devices")
    p.add_argument("--vlan", type=int, metavar="N", help="number the VLANs N, N+10, N+20...")
    output = p.add_mutually_exclusive_group()
    output.add_argument("--csv", action="store_true", help="print CSV instead of a table")
    output.add_argument("--netplan", metavar="INTERFACE", help="print an Ubuntu netplan file (needs --vlan)")
    a = p.parse_args(argv)
    if a.netplan and a.vlan is None:
        p.error("--netplan needs --vlan")
    if len({name for name, _ in a.needs}) != len(a.needs):
        p.error("each name must be used once")
    try:
        rows = plan(a.network, dict(a.needs), a.vlan)
    except ValueError as e:
        p.error(str(e))
    if a.netplan:
        print(netplan(rows, a.netplan), end="")
        return 0
    if a.csv:
        writer = csv.DictWriter(sys.stdout, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return 0
    titles = ["Name", "Subnet", "Mask", "Gateway", "Devices from", "to", "Free"] + ["VLAN"] * (a.vlan is not None)
    print("| " + " | ".join(titles) + " |\n" + "|---" * len(titles) + "|")
    for r in rows:
        print("| " + " | ".join(str(v) for v in r.values()) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
