# Subnet plan

🇬🇧 Splits a network into subnets from the number of devices in each group, and prints the addressing plan as a table.

🇫🇷 Découpe un réseau en sous-réseaux selon le nombre d'équipements de chaque groupe, et affiche le plan d'adressage sous forme de tableau.

## Use

Python 3.10 or later, no dependency.

```bash
python subnet_plan.py 192.168.10.0/24 office=60 cameras=10 link=1
```

```text
| Name | Subnet | Mask | Gateway | Devices from | to | Free |
|---|---|---|---|---|---|---|
| office | 192.168.10.0/26 | 255.255.255.192 | 192.168.10.1 | 192.168.10.2 | 192.168.10.62 | 1 |
| cameras | 192.168.10.64/28 | 255.255.255.240 | 192.168.10.65 | 192.168.10.66 | 192.168.10.78 | 3 |
| link | 192.168.10.80/30 | 255.255.255.252 | 192.168.10.81 | 192.168.10.82 | 192.168.10.82 | 0 |
```

## Tests

```bash
pip install pytest
pytest
```

## Limits

IPv4 only. The first address of each subnet is kept for the gateway. Allow for growth in the numbers you enter.

## Next

- VLAN numbers
- Export to CSV

## Author

Florian Foezon, field service engineer (radar, naval communications, networks) · [foezon.com](https://foezon.com)

Licence [MIT](LICENSE)
