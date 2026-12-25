# 05 - Simulation Mode Guide

Switch to **Simulation** with the stopwatch icon at bottom right, or press Shift+S. Use **Edit Filters** to show only the protocols you need. Click **Reset Simulation** between scenarios.

## Scenario 1 - DHCP (Unit V)

**Filter:** DHCP, ARP.
1. Set RES-PC1 to Static, then back to DHCP.
2. Step through with **Capture / Forward**.
3. Observe: the PC sends a broadcast Discover; CE-RES forwards it as unicast to 10.0.30.2 (helper address); the server answers with an Offer; then Request and Acknowledge.
4. Click the packet envelope and open **Outbound/Inbound PDU Details**. Note the UDP ports (68 client, 67 server) and the relay address added by the router.

## Scenario 2 - Routing between networks (Unit III)

**Filter:** ICMP, ARP.
1. From RES-PC1, send a ping to 198.51.100.10 using **Add Simple PDU**.
2. Observe the ARP first, then the ICMP echo hop by hop: PC, SW-RES, CE-RES, SW-AGG, CORE1, EDGE, UPSTREAM.
3. At each router, open the PDU and record the source and destination **MAC** (changes every hop) and **IP** (stays the same), and the **TTL** (drops by 1 per router).

## Scenario 3 - DNS and HTTP (Units IV and V)

**Filter:** DNS, HTTP, TCP, UDP, ARP.
1. Open the PC web browser and request `www.regionalisp.net`.
2. Observe: DNS query over UDP port 53; then the TCP three-way handshake (SYN, SYN-ACK, ACK) to port 80; then the HTTP GET and response.
3. Record the TCP flags and port numbers from the PDU details.

## Scenario 4 - OSPF (Unit III)

**Filter:** OSPF only.
1. Run the simulation for about 30 seconds of simulated time and watch Hello packets between routers (multicast 224.0.0.5, every 10 seconds).
2. Shut down EDGE Gi0/1 and observe the link-state updates that follow.

## Scenario 5 - Failover

**Filter:** ICMP, OSPF.
1. Send a ping to 198.51.100.10 and note the path.
2. Shut down EDGE Gi0/1, run again, and compare the new path with T13 in the test plan.

## What to record

| Scenario | Packet / PDU | Device | Layer details noted | Screenshot |
|---|---|---|---|---|
| | | | | |
