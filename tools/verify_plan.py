"""Checks the ISP addressing plan, cross-checks configs/*.txt against it,
and computes the expected OSPF paths used in docs/04_Test_Plan.md.
Standard library only. Run:  python tools/verify_plan.py
This does NOT run Cisco Packet Tracer; it only checks the plan on paper."""
import heapq
import ipaddress as ipa
import re
import sys
from pathlib import Path

CONFIGS = Path(__file__).resolve().parent.parent / "configs"

PLAN = {
    "UPSTREAM": {"Gi0/0": "203.0.113.1/30", "Lo0": "198.51.100.10/32"},
    "EDGE": {"Gi0/0": "203.0.113.2/30", "Gi0/1": "10.0.0.1/30",
             "Gi0/2": "10.0.0.5/30", "Lo0": "10.255.255.1/32"},
    "CORE1": {"Gi0/0": "10.0.0.2/30", "Gi0/1": "10.0.0.9/30",
              "Gi0/2": "10.0.20.1/29", "Lo0": "10.255.255.2/32"},
    "CORE2": {"Gi0/0": "10.0.0.6/30", "Gi0/1": "10.0.0.10/30",
              "Gi0/2": "10.0.30.1/28", "Lo0": "10.255.255.3/32"},
    "CE-RES": {"Gi0/0": "10.0.20.2/29", "Gi0/1": "192.168.10.129/26",
               "Lo0": "10.255.255.11/32"},
    "CE-BUS": {"Gi0/0": "10.0.20.3/29", "Gi0/1": "192.168.10.193/26",
               "Lo0": "10.255.255.12/32"},
    "CE-EDU": {"Gi0/0": "10.0.20.4/29", "Gi0/1": "192.168.10.1/25",
               "Lo0": "10.255.255.13/32"},
}
SERVER = ("10.0.30.2/28", "10.0.30.1")  # address, default gateway
# name: (gateway, start ip, max users)
POOLS = {"RES": ("192.168.10.129", "192.168.10.130", 50),
         "BUS": ("192.168.10.193", "192.168.10.194", 50),
         "EDU": ("192.168.10.1", "192.168.10.2", 100)}
# OSPF links: id -> {router: interface}. Cost 1 per Gigabit link.
P2P = {"EDGE-CORE1": {"EDGE": "Gi0/1", "CORE1": "Gi0/0"},
       "EDGE-CORE2": {"EDGE": "Gi0/2", "CORE2": "Gi0/0"},
       "CORE1-CORE2": {"CORE1": "Gi0/1", "CORE2": "Gi0/1"}}
ACCESS = {"CORE1": "Gi0/2", "CE-RES": "Gi0/0", "CE-BUS": "Gi0/0", "CE-EDU": "Gi0/0"}

errors = []
def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        errors.append(msg)

def addr(dev, ifc):
    return ipa.ip_interface(PLAN[dev][ifc])

# 1. addressing sanity
seen = {}
nets = {}
for dev, ifs in PLAN.items():
    for ifc, a in ifs.items():
        i = ipa.ip_interface(a)
        if i.network.prefixlen < 31:
            check(i.ip not in (i.network.network_address, i.network.broadcast_address),
                  f"{dev} {ifc} {a} is a usable host address")
        seen.setdefault(i.ip, []).append(f"{dev} {ifc}")
        nets.setdefault(i.network, []).append(f"{dev} {ifc}")
srv = ipa.ip_interface(SERVER[0])
seen.setdefault(srv.ip, []).append("ISP-SERVER")
nets.setdefault(srv.network, []).append("ISP-SERVER")
check(all(len(v) == 1 for v in seen.values()), "no duplicate IP addresses")
nl = list(nets)
check(not any(a != b and a.overlaps(b) for a in nl for b in nl), "no overlapping subnets")
for n, m in nets.items():
    if n.prefixlen == 30:
        check(len(m) == 2, f"/30 link {n} has exactly 2 interfaces")
check(ipa.ip_address(SERVER[1]) == addr("CORE2", "Gi0/2").ip, "server gateway = CORE2 Gi0/2")

# 2. DHCP pools
for name, (gw, start, mx) in POOLS.items():
    ce = {"RES": "CE-RES", "BUS": "CE-BUS", "EDU": "CE-EDU"}[name]
    lan = addr(ce, "Gi0/1")
    first = ipa.ip_address(start)
    last = first + mx - 1
    check(ipa.ip_address(gw) == lan.ip, f"pool {name}: gateway = {ce} Gi0/1")
    check(first in lan.network and last in lan.network and lan.ip not in (first, last)
          and not (first <= lan.ip <= last),
          f"pool {name}: {first}-{last} inside {lan.network}, excludes gateway")

# 3. configs vs plan
def short(n):
    return n.replace("GigabitEthernet", "Gi").replace("Loopback", "Lo")

for dev, ifs in PLAN.items():
    text = (CONFIGS / f"{dev}.txt").read_text().splitlines()
    cur, found, nets_ospf = None, {}, []
    for line in text:
        m = re.match(r"interface (\S+)", line)
        if m:
            cur = short(m.group(1))
        elif line.startswith("router ospf"):
            cur = None
        m = re.match(r"\s+ip address (\S+) (\S+)", line)
        if m and cur:
            found[cur] = str(ipa.ip_interface(f"{m.group(1)}/{m.group(2)}"))
        m = re.match(r"\s+network (\S+) (\S+) area 0", line)
        if m:
            w = int(ipa.ip_address(m.group(2)))
            mask = ipa.ip_address(0xFFFFFFFF ^ w)
            nets_ospf.append(ipa.ip_network(f"{m.group(1)}/{mask}"))
    check(found == ifs, f"{dev}: config addresses match plan")
    for ifc, a in ifs.items():
        if dev == "UPSTREAM":
            continue  # simulated upstream uses static routes, not OSPF
        covered = any(ipa.ip_interface(a).ip in n for n in nets_ospf)
        should = not a.startswith("203.0.113")
        check(covered == should, f"{dev} {ifc}: OSPF network statement {'covers' if should else 'excludes'} it")
    if dev.startswith("CE-"):
        check("ip helper-address 10.0.30.2" in "\n".join(text), f"{dev}: DHCP helper = server")

# 4. expected OSPF paths (hop IP = ingress interface of each router)
def graph(down=()):
    g = {}
    def add(a, b, c):
        g.setdefault(a, {})[b] = c
    for lid, m in P2P.items():
        if lid in down:
            continue
        (a, _), (b, _) = m.items()
        add(a, b, 1); add(b, a, 1)
    if "ACCESS" not in down:
        for r in ACCESS:
            add(r, "SEG", 1); add("SEG", r, 0)
    return g

def route(src, dst, down=()):
    g = graph(down)
    dist, prev, pq = {src: 0}, {}, [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9):
            continue
        for v, c in g.get(u, {}).items():
            if d + c < dist.get(v, 1e9):
                dist[v], prev[v] = d + c, u
                heapq.heappush(pq, (d + c, v))
    if dst not in dist:
        return None
    path = [dst]
    while path[-1] != src:
        path.append(prev[path[-1]])
    return [p for p in reversed(path) if p != "SEG"]

def ingress(a, b):
    for lid, m in P2P.items():
        if a in m and b in m:
            return str(addr(b, m[b]).ip)
    return str(addr(b, ACCESS[b]).ip)

def trace(ce, dst_router, tail, down=()):
    p = route(ce, dst_router, down)
    if p is None:
        return None
    hops = [str(addr(ce, "Gi0/1").ip)]
    hops += [ingress(a, b) for a, b in zip(p, p[1:])]
    return hops + tail

print("\nExpected traceroute hops (ingress IPs):")
cases = [("normal", ()), ("CORE1-CORE2 down", ("CORE1-CORE2",)),
         ("EDGE-CORE1 down", ("EDGE-CORE1",)), ("EDGE-CORE2 down", ("EDGE-CORE2",)),
         ("access uplink down", ("ACCESS",))]
for ce in ("CE-RES", "CE-BUS", "CE-EDU"):
    for label, down in cases[:3]:
        net = trace(ce, "EDGE", ["198.51.100.10"], down)
        srvp = trace(ce, "CORE2", ["10.0.30.2"], down)
        print(f"{ce:7} {label:18} internet: {net}")
        print(f"{'':7} {'':18} server  : {srvp}")
print("EDU->BUS", trace("CE-EDU", "CE-BUS", []))
print("RES->EDU", trace("CE-RES", "CE-EDU", []))
print("access uplink down, RES->EDGE:", trace("CE-RES", "EDGE", [], ("ACCESS",)))
print("\nRESULT:", "ALL CHECKS PASSED" if not errors else f"{len(errors)} FAILED")
sys.exit(1 if errors else 0)
