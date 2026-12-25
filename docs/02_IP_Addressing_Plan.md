# 02 - IP Addressing and Subnetting Plan

## Address blocks

| Block | Use |
|---|---|
| 203.0.113.0/30 | ISP-to-upstream link (TEST-NET-3 documentation range) |
| 198.51.100.10/32 | Simulated internet host on UPSTREAM (TEST-NET-2) |
| 10.0.0.0/24 | ISP core point-to-point links (/30s) |
| 10.0.20.0/29 | Customer access segment |
| 10.0.30.0/28 | ISP services segment |
| 10.255.255.0/24 | Router loopbacks (OSPF router IDs) |
| 192.168.10.0/24 | Customer LANs, split with VLSM |

## VLSM for customer LANs (192.168.10.0/24)

Largest network first, so no space is wasted.

| Customer | Subnet | Mask | Usable hosts | Gateway | Broadcast |
|---|---|---|---|---|---|
| Educational | 192.168.10.0/25 | 255.255.255.128 | 126 | 192.168.10.1 | 192.168.10.127 |
| Residential | 192.168.10.128/26 | 255.255.255.192 | 62 | 192.168.10.129 | 192.168.10.191 |
| Business | 192.168.10.192/26 | 255.255.255.192 | 62 | 192.168.10.193 | 192.168.10.255 |

The three subnets add up to exactly 128 + 64 + 64 = 256 addresses.

## Router interfaces

| Device | Interface | IP address | Mask | Connected to |
|---|---|---|---|---|
| UPSTREAM | Gi0/0 | 203.0.113.1 | /30 | EDGE |
| UPSTREAM | Lo0 | 198.51.100.10 | /32 | (simulated internet host) |
| EDGE | Gi0/0 | 203.0.113.2 | /30 | UPSTREAM |
| EDGE | Gi0/1 | 10.0.0.1 | /30 | CORE1 |
| EDGE | Gi0/2 | 10.0.0.5 | /30 | CORE2 |
| EDGE | Lo0 | 10.255.255.1 | /32 | router ID |
| CORE1 | Gi0/0 | 10.0.0.2 | /30 | EDGE |
| CORE1 | Gi0/1 | 10.0.0.9 | /30 | CORE2 |
| CORE1 | Gi0/2 | 10.0.20.1 | /29 | SW-AGG |
| CORE1 | Lo0 | 10.255.255.2 | /32 | router ID |
| CORE2 | Gi0/0 | 10.0.0.6 | /30 | EDGE |
| CORE2 | Gi0/1 | 10.0.0.10 | /30 | CORE1 |
| CORE2 | Gi0/2 | 10.0.30.1 | /28 | SW-SRV |
| CORE2 | Lo0 | 10.255.255.3 | /32 | router ID |
| CE-RES | Gi0/0 | 10.0.20.2 | /29 | SW-AGG |
| CE-RES | Gi0/1 | 192.168.10.129 | /26 | Residential LAN |
| CE-RES | Lo0 | 10.255.255.11 | /32 | router ID |
| CE-BUS | Gi0/0 | 10.0.20.3 | /29 | SW-AGG |
| CE-BUS | Gi0/1 | 192.168.10.193 | /26 | Business LAN |
| CE-BUS | Lo0 | 10.255.255.12 | /32 | router ID |
| CE-EDU | Gi0/0 | 10.0.20.4 | /29 | SW-AGG |
| CE-EDU | Gi0/1 | 192.168.10.1 | /25 | Educational LAN |
| CE-EDU | Lo0 | 10.255.255.13 | /32 | router ID |

## Hosts

| Device | IP | Mask | Gateway | DNS |
|---|---|---|---|---|
| ISP-SERVER | 10.0.30.2 | 255.255.255.240 | 10.0.30.1 | 10.0.30.2 |
| RES-PC1, RES-PC2 | DHCP (192.168.10.130 onward) | /26 | 192.168.10.129 | 10.0.30.2 |
| BUS-PC1, BUS-PC2 | DHCP (192.168.10.194 onward) | /26 | 192.168.10.193 | 10.0.30.2 |
| EDU-PC1, EDU-PC2 | DHCP (192.168.10.2 onward) | /25 | 192.168.10.1 | 10.0.30.2 |

## Routing summary

- **OSPF process 1, area 0** on EDGE, CORE1, CORE2, CE-RES, CE-BUS, CE-EDU.
- **EDGE** has a static default route to 203.0.113.1 and runs `default-information originate`, so every other router learns a default route (shown as `O*E2`).
- **UPSTREAM** is outside OSPF. It has static routes back to 10.0.0.0/8 and 192.168.0.0/16 via EDGE.
- **Customer LAN interfaces** are passive in OSPF, so no OSPF packets leave toward PCs.
- **Cost:** every Gigabit link has OSPF cost 1 (Packet Tracer default).
