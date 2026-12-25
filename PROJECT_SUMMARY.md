# Project Summary

**Title:** Design and Implementation of a Private ISP Network Using Cisco Packet Tracer

**What it is:** A simulated regional ISP serving Residential, Business and Educational customers through a shared routing core, with a simulated upstream internet link.

| Item | Detail |
|---|---|
| Tool | Cisco Packet Tracer 8.x |
| Devices | 7 routers (2911), 5 switches (2960), 1 server, 6 PCs |
| Routing | OSPF area 0, static default route from EDGE |
| Redundancy | Triangle EDGE / CORE1 / CORE2 with a redundant core link |
| Services | DHCP (3 pools), DNS (`www.regionalisp.net`), HTTP |
| Subnetting | VLSM of 192.168.10.0/24 into /25, /26, /26 |
| Excluded | NAT/PAT, ACLs, BGP, IPv6 |
| Syllabus focus | Unit III (routing); supports Units II, IV, V |

**Customer networks**

| Customer | Subnet | Gateway |
|---|---|---|
| Educational | 192.168.10.0/25 | 192.168.10.1 |
| Residential | 192.168.10.128/26 | 192.168.10.129 |
| Business | 192.168.10.192/26 | 192.168.10.193 |

**Quick start:** open `README.md`, cable the devices from `docs/01`, paste each file in `configs/`, set up the server from `docs/03`, set PCs to DHCP, then run `docs/04`.

**Important notes**
- No `.pkt` file is included; you build it from the instructions.
- Expected test results are calculated, not observed. Record your own results in the report.
- No passwords or demo accounts are configured.
