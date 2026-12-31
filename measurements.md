# Measurements

Two laptops, 31 December 2026.

| Measurement | Home Wi-Fi | Phone hotspot |
|---|---|---|
| Ping min / avg / max (ms) | 4 / 10 / 49 | 4 / 16 / 372 |
| Ping packets lost | 0% | 0% |
| iperf3 TCP (Mbit/s) | 73.7 | 10.5 |
| iperf3 UDP, 50M target (Mbit/s) | 49.8 | 21.3 |
| iperf3 UDP loss | 0.22% | 2% |
| Chat round trip min / avg / max (ms) | 5.95 / 8.16 / 11.53 | 4.92 / 11.83 / 43.24 |

## What we noticed
- Home Wi-Fi was faster. TCP reached 73.7 Mbit/s, about 7 times more than the hotspot's 10.5 Mbit/s.
- The hotspot was less steady. Its highest ping was 372 ms, compared with 49 ms on home Wi-Fi.
- UDP lost more packets on the hotspot (2%) than on Wi-Fi (0.22%), because UDP does not resend lost packets.
- TCP resends lost packets and slows down when the network is busy, so the data arrives complete but more slowly.
- The hotspot was probably slower because one phone had to pass all the traffic between both laptops.
