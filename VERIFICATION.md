# Verification

## Verified (by `tools/verify_plan.py`, 61 checks, all passed)

- Every interface address is a valid host address in its subnet.
- No duplicate IP addresses and no overlapping subnets.
- Each /30 link has exactly two interfaces.
- The server gateway equals CORE2 Gi0/2.
- DHCP pools sit inside their customer subnets and exclude the gateway, and each pool gateway equals the CE router LAN address.
- Interface addresses in `configs/*.txt` match the addressing plan.
- OSPF `network` statements cover every ISP interface and exclude the upstream link.
- Each CE router has `ip helper-address 10.0.30.2`.
- Expected `tracert` paths (normal and failover) were computed with a shortest-path calculation using cost 1 per Gigabit link, and are used in `docs/04_Test_Plan.md`.

## Not verified

- **The topology was never run in Cisco Packet Tracer.** I cannot run it in this environment.
- CLI syntax was written for Packet Tracer 8.x 2911/2960 devices but not tested on a device.
- DHCP relay behaviour, OSPF neighbor states, and timing during failover (including the roughly 40 s dead-interval note in T14) are expected from standard behaviour, not observed.
- Exact addresses PCs receive from DHCP depend on request order.
- The Word report was checked as a file only (see below) and contains no real results or screenshots.

## Manual verification

Run the tests in `docs/04_Test_Plan.md` and record outcomes in the report. If a result differs from the expectation, compare your cabling and configs with the plan, and use the troubleshooting table in `README.md`.

## Known limitations

- The access uplink (CORE1 to SW-AGG) is a single point of failure.
- Inter-customer traffic crosses SW-AGG directly between CE routers and does not enter the core.
- No NAT, so the simulated upstream needs static return routes to private address space.
