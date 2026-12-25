# Private ISP Network Simulation (Cisco Packet Tracer)

A small regional ISP with a simulated upstream link, an OSPF core with a redundant path, three customer networks (Residential, Business, Educational), and DHCP, DNS and HTTP services.

> **Important:** This package contains the design, ready-to-paste configurations, test plan and report. It does **not** contain a `.pkt` file, because that format cannot be generated outside Packet Tracer. You build the topology once (about 30-45 minutes) by following the steps below. Nothing here has been run in Packet Tracer; see `VERIFICATION.md`.

## What is in this package

| Path | Purpose |
|---|---|
| `README.md` | This guide: build steps, files, troubleshooting |
| `PROJECT_SUMMARY.md` | One-page overview |
| `VERIFICATION.md` | What was checked and what was not |
| `docs/01_Topology_and_Cabling.md` | Device list, diagram, cabling table, design notes |
| `docs/02_IP_Addressing_Plan.md` | Subnetting (VLSM), every IP address, routing summary |
| `docs/03_Server_Setup.md` | DHCP pools, DNS records, web page, PC settings |
| `docs/04_Test_Plan.md` | Connectivity, failover and fault-injection tests with expected results |
| `docs/05_Simulation_Mode_Guide.md` | What to capture in Simulation Mode |
| `configs/*.txt` | CLI configuration for each router, plus switch note |
| `report/ISP_Network_Project_Report.docx` | Full report with placeholders for your screenshots and results |
| `tools/verify_plan.py` | Checks the addressing plan and configs on paper |

## Requirements

- Windows 10/11 and **Cisco Packet Tracer 8.x** (free from Cisco Networking Academy)
- Optional: Python 3.8+ for `tools/verify_plan.py` (no packages to install)

## Build steps

### 1. Place and cable the devices
Follow `docs/01_Topology_and_Cabling.md`. Use 2911 routers and 2960 switches. Rename each device (click it, **Config** tab, **Display Name**). Cabling mistakes are the most common problem, so check the link lights turn green after the routers are configured.

### 2. Configure the routers
Open each router, **CLI** tab, press Enter at the prompt, then paste the whole file from `configs/` (one router at a time). Order: `UPSTREAM`, `EDGE`, `CORE1`, `CORE2`, `CE-RES`, `CE-BUS`, `CE-EDU`.

If the paste drops characters, paste in smaller parts. Each file ends with `write memory`, which saves the config.

Switches need no configuration; see `configs/SWITCHES.txt` for the optional hostname.

### 3. Check OSPF before continuing
On CORE1 run `show ip ospf neighbor` and `show ip route`. Expect 5 neighbors in FULL state and a default route (`O*E2`). Allow up to a minute for adjacencies; the simulation can be fast-forwarded with the **Fast Forward Time** button.

### 4. Configure ISP-SERVER
Follow `docs/03_Server_Setup.md`: static IP, then DHCP pools, DNS records and the web page.

### 5. Set PCs to DHCP
Desktop > IP Configuration > DHCP, on all six PCs.

### 6. Test
Work through `docs/04_Test_Plan.md`, then capture packets using `docs/05_Simulation_Mode_Guide.md`. Fill in `report/ISP_Network_Project_Report.docx` with your own results and screenshots, and save your own `.pkt` file.

## Optional: check the plan with Python

```cmd
cd ISP_Network_Project
python tools\verify_plan.py
```

It checks subnets, duplicate IPs, DHCP pool ranges, that the configs match the plan, and prints the expected OSPF paths used in the test plan. It does not simulate Packet Tracer.

## Main design points

| Item | Choice |
|---|---|
| Routing | OSPF process 1, single area 0, all Gigabit links cost 1 |
| Default route | Static on EDGE, advertised with `default-information originate` |
| Redundancy | EDGE, CORE1 and CORE2 form a triangle; the CORE1-CORE2 link is the redundant one |
| Customer separation | One subnet and one CE router per customer; no ACLs (all customers can reach each other) |
| DHCP | One server, three pools, `ip helper-address` on each CE router |
| Not included | NAT/PAT, ACLs, BGP, IPv6 (see future work) |

## Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| Link light stays red | Wrong cable type (use cross-over for router-to-router) or interface still shut down. Run `no shutdown` |
| No OSPF neighbors | Interface down, wrong IP/mask, or missing `network` statement. Check `show ip interface brief` and `show run | section ospf` |
| Neighbor stuck in EXSTART/INIT | Usually the first seconds after config; wait or fast-forward. If it persists, toggle the interface with `shutdown` / `no shutdown` |
| PC shows 169.254.x.x | DHCP failed. Check server DHCP is On, pool exists, CE router has `ip helper-address 10.0.30.2`, and server gateway is 10.0.30.1. Then set the PC to Static and back to DHCP |
| PC gets an address from the wrong pool | Pool gateway or start IP does not match the customer subnet; compare with `docs/03_Server_Setup.md` |
| `nslookup` fails but ping to 10.0.30.2 works | DNS service Off or record missing/misspelled |
| Web page does not load | HTTP service Off, or the PC has no DNS server (renew DHCP) |
| Ping to 198.51.100.10 fails | EDGE default route missing, `default-information originate` missing, or UPSTREAM missing its return routes |
| Pasted config looks garbled | Paste smaller chunks; check `show run` afterwards |
| First ping always times out | Normal: ARP resolution |
| Wrong results after `shutdown` tests | Run `no shutdown` on the interface you disabled and wait for OSPF to settle |

## Security and credentials

No passwords, enable secrets or SSH are configured, to keep the lab simple. There are no demo accounts. For a real router you would add `enable secret`, console and VTY passwords, and restrict VTY access.

## Completed-feature checklist

- [x] Topology, cabling and addressing plan (VLSM)
- [x] Router configurations (OSPF, default route, DHCP relay)
- [x] DHCP, DNS and HTTP server setup steps
- [x] Redundant core link with failover tests
- [x] Test plan, fault-injection exercises, Simulation Mode guide
- [x] Word report with placeholders
- [ ] Building and running it in Packet Tracer (you do this)
- [ ] NAT/PAT and ACLs (excluded by your choice)

## Optional future improvements

Redundant access uplink (a second CORE router on the access segment), ACLs between customers, NAT/PAT, BGP between ISP and upstream, IPv6, and monitoring with SNMP/syslog.
