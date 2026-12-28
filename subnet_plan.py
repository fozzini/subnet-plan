"""Split a network into subnets from a list of needs, and print the addressing plan."""
import argparse
import ipaddress
import math


def plan(network, needs):
    """needs: {name: number of devices}. The largest subnets are placed first."""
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
        position += size
    return rows


def parse_need(text):
    name, _, count = text.rpartition("=")
    if not name or not count.isdigit():
        raise argparse.ArgumentTypeError(f"{text!r}: write name=number, for example office=40")
    return name, int(count)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("network", help="for example 192.168.10.0/24")
    p.add_argument("needs", nargs="+", type=parse_need, metavar="name=devices")
    a = p.parse_args(argv)
    if len({name for name, _ in a.needs}) != len(a.needs):
        p.error("each name must be used once")
    try:
        rows = plan(a.network, dict(a.needs))
    except ValueError as e:
        p.error(str(e))
    print("| Name | Subnet | Mask | Gateway | Devices from | to | Free |\n|---|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(str(v) for v in r.values()) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
