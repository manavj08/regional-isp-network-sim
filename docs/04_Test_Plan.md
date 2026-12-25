# 04 - Test Plan

Expected results below come from the addressing plan and an OSPF shortest-path calculation (`tools/verify_plan.py`). **They have not been observed in Packet Tracer.** Record what you actually see in the "Actual" column of your report.

Packet Tracer drops the first ping (ARP). `Request timed out` on packet 1 followed by replies is normal.

## Phase A - Normal operation

| ID | Test | Where / command | Expected result |
|---|---|---|---|
| T01 | Interfaces up | `show ip interface brief` on every router | All used interfaces `up/up` |
| T02 | OSPF neighbors | `show ip ospf neighbor` | EDGE: CORE1, CORE2 (FULL). CORE1: EDGE, CORE2, CE-RES, CE-BUS, CE-EDU (FULL). CORE2: EDGE, CORE1 (FULL). Each CE: CORE1 (FULL/DR) plus the other two CEs (2WAY/DROTHER) |
| T03 | Routing table | `show ip route` on CE-RES | `O` routes for 192.168.10.0/25, 192.168.10.192/26, 10.0.30.0/28; `O*E2 0.0.0.0/0 via 10.0.20.1` |
| T04 | DHCP | All 6 PCs set to DHCP | Each PC gets an address in its pool, the right gateway, DNS 10.0.30.2 |
| T05 | Gateway reachable | `ping` own gateway from each PC | Replies |
| T06 | Same LAN | RES-PC1 to RES-PC2 | Replies |
| T07 | Between customers | RES-PC1 to BUS-PC1, then to EDU-PC1 | Replies (no ACLs, so all permitted) |
| T08 | Server reachable | PC `ping 10.0.30.2` | Replies |
| T09 | DNS | PC command prompt: `nslookup www.regionalisp.net` | `Address: 10.0.30.2` |
| T10 | HTTP | PC Web Browser: `www.regionalisp.net` | "Welcome to Regional ISP" page |
| T11 | Internet | `ping 198.51.100.10` from a PC; also `tracert 198.51.100.10` | Replies. Hops from RES-PC1: 192.168.10.129, 10.0.20.1, 10.0.0.1, 198.51.100.10 |

Expected `tracert` to the server (10.0.30.2) from RES-PC1: 192.168.10.129, 10.0.20.1, 10.0.0.10, 10.0.30.2.

Expected `tracert` between customers (RES-PC1 to EDU-PC1): 192.168.10.129, 10.0.20.4, then the PC. The path stays on SW-AGG and does not enter the core.

## Phase B - Redundancy and failover

Before each test, start `ping -t 198.51.100.10` (or `ping -t 10.0.30.2`) on RES-PC1 in a command prompt. Restore with `no shutdown` afterwards.

| ID | Action | Expected result |
|---|---|---|
| T12 | On CORE1: `interface g0/1` then `shutdown`. Then `tracert 10.0.30.2` from RES-PC1 | Traffic to the server reroutes via EDGE: 192.168.10.129, 10.0.20.1, 10.0.0.1, 10.0.0.6, 10.0.30.2. Internet path is unchanged. After `no shutdown`, the 3-hop path returns |
| T13 | On EDGE: `interface g0/1` then `shutdown`. Then `tracert 198.51.100.10` from RES-PC1 | Internet traffic reroutes via CORE2: 192.168.10.129, 10.0.20.1, 10.0.0.10, 10.0.0.5, 198.51.100.10. Server path is unchanged. Few or no lost pings, because the interface goes down on both ends at once |
| T14 | On CORE1: `interface g0/2` then `shutdown` | Not redundant, so internet and server become unreachable. Right after the shutdown the CE routers may still hold the old routes for up to about 40 s (OSPF dead interval). Then RES-PC1 gets `Destination host unreachable`. RES-PC1 to EDU-PC1 still works across SW-AGG |

Useful checks during failover: `show ip route`, `show ip ospf neighbor`, `show ip ospf database`.

## Phase C - Fault injection (troubleshooting)

| ID | Fault | Symptom | Diagnose | Fix |
|---|---|---|---|---|
| F1 | RES-PC1 set to static 192.168.10.130 with mask 255.255.255.0 | Ping to EDU-PC1 (192.168.10.x) times out; internet still works | `ipconfig` shows /24; the PC thinks EDU is on-link and ARPs for it | Set mask 255.255.255.192 or return to DHCP |
| F2 | RES-PC1 static, wrong gateway (e.g. 192.168.10.1) | Only same-LAN ping works | `ipconfig`, then ping the gateway | Gateway 192.168.10.129 |
| F3 | On CE-BUS: `no network 192.168.10.192 0.0.0.63 area 0` | Others cannot reach BUS PCs; BUS PCs time out | `show ip route` on CE-RES: no route to 192.168.10.192/26 | Re-add the network statement |
| F4 | On CE-EDU Gi0/1: `no ip helper-address` | EDU PCs get 169.254.x.x | `show run` on CE-EDU; Simulation Mode shows the Discover stopping at the router | `ip helper-address 10.0.30.2` |
| F5 | Delete the DNS record on ISP-SERVER | `nslookup` fails; `ping 10.0.30.2` and browsing by IP still work | Compare name vs IP tests | Re-add the A record |
| F6 | On EDGE: `no default-information originate` | Internet unreachable; server and customers still work. CE routers lose `O*E2` | `show ip route` on CE-RES, then on EDGE | Restore the command |

After each fault, fix it and confirm normal operation before the next.

## Result log template

| ID | Date | Command / action | Actual result | Pass / Fail | Screenshot |
|---|---|---|---|---|---|
| T01 | | | | | |
