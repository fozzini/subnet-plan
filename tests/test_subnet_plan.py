import ipaddress
import pytest
import yaml
from subnet_plan import main, plan


def test_plan():
    rows = plan("192.168.10.0/24", {"cameras": 10, "office": 60, "link": 1})
    assert [(r["name"], r["subnet"]) for r in rows] == [
        ("office", "192.168.10.0/26"), ("cameras", "192.168.10.64/28"), ("link", "192.168.10.80/30")]
    assert rows[0]["gateway"] == "192.168.10.1" and rows[0]["last"] == "192.168.10.62"
    assert (rows[2]["first"], rows[2]["last"], rows[2]["free"]) == ("192.168.10.82", "192.168.10.82", 0)


def test_limit_61_devices():  # 64 addresses - network - broadcast - gateway
    assert plan("10.0.0.0/24", {"a": 61})[0]["subnet"].endswith("/26")
    assert plan("10.0.0.0/24", {"a": 62})[0]["subnet"].endswith("/25")


def test_no_overlap():
    nets = [ipaddress.ip_network(r["subnet"]) for r in plan("10.0.0.0/16", {str(i): i * 7 for i in range(1, 40)})]
    assert not any(a.overlaps(b) for i, a in enumerate(nets) for b in nets[i + 1:])


def test_too_small():
    with pytest.raises(ValueError):
        plan("10.0.0.0/28", {"a": 12, "b": 5})


@pytest.mark.parametrize("args", [["10.0.0.1/24", "a=5"], ["10.0.0.0/24", "a"], ["10.0.0.0/24", "a=1", "a=2"]])
def test_bad_input(args):
    with pytest.raises(SystemExit):
        main(args)


NEEDS = ["192.168.10.0/24", "office=60", "cameras=10"]


def test_csv_with_vlan(capsys):
    assert main([*NEEDS, "--vlan", "10", "--csv"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "name,subnet,mask,gateway,first,last,free,vlan"
    assert lines[2] == "cameras,192.168.10.64/28,255.255.255.240,192.168.10.65,192.168.10.66,192.168.10.78,3,20"


def test_netplan(capsys):
    assert main([*NEEDS, "--vlan", "10", "--netplan", "enp3s0"]) == 0
    vlan = yaml.safe_load(capsys.readouterr().out)["network"]["vlans"]["vlan20"]
    assert vlan == {"id": 20, "link": "enp3s0", "addresses": ["192.168.10.65/28"]}


@pytest.mark.parametrize("args", [["--netplan", "eth0"], ["--vlan", "4090"], ["--vlan", "0"]])
def test_bad_vlan(args):
    with pytest.raises(SystemExit):
        main([*NEEDS, *args])
