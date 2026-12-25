# 01 - Topology and Cabling

## Devices (19)

| Qty | Device | Packet Tracer model | Names |
|---|---|---|---|
| 7 | Router | Cisco 2911 | UPSTREAM, EDGE, CORE1, CORE2, CE-RES, CE-BUS, CE-EDU |
| 5 | Switch | Cisco 2960 | SW-AGG, SW-SRV, SW-RES, SW-BUS, SW-EDU |
| 1 | Server | Server-PT | ISP-SERVER (DHCP + DNS + HTTP) |
| 6 | PC | PC-PT | RES-PC1, RES-PC2, BUS-PC1, BUS-PC2, EDU-PC1, EDU-PC2 |

## Diagram

```mermaid
graph TD
    UP["UPSTREAM<br/>Lo0 198.51.100.10"] ---|"203.0.113.0/30"| EDGE
    EDGE ---|"10.0.0.0/30"| CORE1
    EDGE ---|"10.0.0.4/30"| CORE2
    CORE1 ---|"10.0.0.8/30 (redundant)"| CORE2
    CORE1 ---|"10.0.20.0/29"| SWAGG["SW-AGG"]
    SWAGG --- CERES["CE-RES"]
    SWAGG --- CEBUS["CE-BUS"]
    SWAGG --- CEEDU["CE-EDU"]
    CERES --- SWRES["SW-RES"] --- R1["RES-PC1"]
    SWRES --- R2["RES-PC2"]
    CEBUS --- SWBUS["SW-BUS"] --- B1["BUS-PC1"]
    SWBUS --- B2["BUS-PC2"]
    CEEDU --- SWEDU["SW-EDU"] --- E1["EDU-PC1"]
    SWEDU --- E2["EDU-PC2"]
    CORE2 ---|"10.0.30.0/28"| SWSRV["SW-SRV"] --- SRV["ISP-SERVER"]
```

The EDGE, CORE1 and CORE2 routers form a triangle. Any single link in the triangle can fail and OSPF still finds a path.

## Cabling table

Use **Copper Cross-Over** for router-to-router and **Copper Straight-Through** for everything else.

| # | From | Port | To | Port | Cable |
|---|---|---|---|---|---|
| 1 | UPSTREAM | Gi0/0 | EDGE | Gi0/0 | Cross-over |
| 2 | EDGE | Gi0/1 | CORE1 | Gi0/0 | Cross-over |
| 3 | EDGE | Gi0/2 | CORE2 | Gi0/0 | Cross-over |
| 4 | CORE1 | Gi0/1 | CORE2 | Gi0/1 | Cross-over (redundant link) |
| 5 | CORE1 | Gi0/2 | SW-AGG | Fa0/1 | Straight |
| 6 | SW-AGG | Fa0/2 | CE-RES | Gi0/0 | Straight |
| 7 | SW-AGG | Fa0/3 | CE-BUS | Gi0/0 | Straight |
| 8 | SW-AGG | Fa0/4 | CE-EDU | Gi0/0 | Straight |
| 9 | CORE2 | Gi0/2 | SW-SRV | Fa0/1 | Straight |
| 10 | SW-SRV | Fa0/2 | ISP-SERVER | Fa0 | Straight |
| 11 | CE-RES | Gi0/1 | SW-RES | Fa0/1 | Straight |
| 12 | SW-RES | Fa0/2, Fa0/3 | RES-PC1, RES-PC2 | Fa0 | Straight |
| 13 | CE-BUS | Gi0/1 | SW-BUS | Fa0/1 | Straight |
| 14 | SW-BUS | Fa0/2, Fa0/3 | BUS-PC1, BUS-PC2 | Fa0 | Straight |
| 15 | CE-EDU | Gi0/1 | SW-EDU | Fa0/1 | Straight |
| 16 | SW-EDU | Fa0/2, Fa0/3 | EDU-PC1, EDU-PC2 | Fa0 | Straight |

## Design notes

- **Three layers:** UPSTREAM (simulated internet), EDGE/CORE1/CORE2 (ISP), CE-* (customer-edge, one per customer).
- **Access segment:** CORE1 and the three CE routers share one switch (SW-AGG) and one /29. CORE1 is the OSPF DR (priority 100); CE routers have priority 0.
- **Inter-customer traffic** takes the shortest OSPF path, which is directly between CE routers across SW-AGG. It does not reach the core. This is expected in this design.
- **Single point of failure:** the CORE1-to-SW-AGG link. It is not redundant. Failing it is test T14 and shows why access redundancy matters.
- **No NAT/ACL:** the UPSTREAM router has static return routes to 10.0.0.0/8 and 192.168.0.0/16 instead.
