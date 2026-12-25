# 03 - ISP-SERVER Setup (DHCP, DNS, HTTP)

First set a static IP on the server: **Desktop > IP Configuration**.

| Field | Value |
|---|---|
| IPv4 Address | 10.0.30.2 |
| Subnet Mask | 255.255.255.240 |
| Default Gateway | 10.0.30.1 |
| DNS Server | 10.0.30.2 |

## 1. DHCP (Services > DHCP)

Set **Service = On**. Add three pools with **Add** (leave `serverPool` as is). Pool names are only labels.

| Pool Name | Default Gateway | DNS Server | Start IP Address | Subnet Mask | Max Users |
|---|---|---|---|---|---|
| RES | 192.168.10.129 | 10.0.30.2 | 192.168.10.130 | 255.255.255.192 | 50 |
| BUS | 192.168.10.193 | 10.0.30.2 | 192.168.10.194 | 255.255.255.192 | 50 |
| EDU | 192.168.10.1 | 10.0.30.2 | 192.168.10.2 | 255.255.255.128 | 100 |

**How requests reach the server:** PCs broadcast DHCP Discover. Each CE router has `ip helper-address 10.0.30.2` on its LAN interface and forwards the request as unicast to the server. The router adds its own LAN address to the packet, and the server uses it to choose the matching pool.

## 2. DNS (Services > DNS)

Set **DNS Service = On**, then add these records.

| Name | Type | Address |
|---|---|---|
| www.regionalisp.net | A Record | 10.0.30.2 |
| ns.regionalisp.net | A Record | 10.0.30.2 |
| portal.regionalisp.net | A Record | 10.0.30.2 |

## 3. HTTP (Services > HTTP)

Set **HTTP = On**. Click **Edit** on `index.html` and replace its content with:

```html
<html><body>
<h1>Welcome to Regional ISP</h1>
<p>Private ISP simulation - Computer Networks mini project.</p>
<p>Served from ISP-SERVER (10.0.30.2).</p>
</body></html>
```

Click **Save**. Leave HTTPS on or off; it is not used.

## 4. PCs

On each PC: **Desktop > IP Configuration > DHCP**. Wait a few seconds. Then check:

| Check | Expected |
|---|---|
| IPv4 address in the right range | RES: 192.168.10.130+, BUS: 192.168.10.194+, EDU: 192.168.10.2+ |
| Default gateway | The customer's CE router LAN address |
| DNS server | 10.0.30.2 |

Open **Desktop > Web Browser**, enter `www.regionalisp.net`. The welcome page should load.

## Notes

- Do the router and server work first, then set the PCs to DHCP. A PC that tried DHCP before the routers were ready shows 169.254.x.x. Switch it to Static, then back to DHCP.
- The exact addresses a PC receives depend on the order of requests. Only the range matters.
