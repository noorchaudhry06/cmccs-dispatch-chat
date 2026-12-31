# CMCCS Dispatch Chat

A TCP chat between the transport office and bus drivers. CN Lab project (CSC-203L), UET Lahore.
Python 3 only, no extra packages. Port: **5075** (5000 + X, X = 75).

## How to run

1. Connect all devices to the same Wi-Fi or hotspot.
2. On the server laptop: `python server.py`. It prints the address clients should use.
   If Windows Firewall asks, allow Python.
3. On each client: `python client.py`, then type the server's address and a name.
   On Android, open `client.py` in a Python app such as Pydroid 3 and run it.

## Commands

| Type | Result |
|---|---|
| any text | message to everyone |
| `/pm NAME message` | private message |
| `/alert message` | incident alert to everyone |
| `/users` | list of online users |
| `/rtt 20` | round-trip time of 20 messages, saved as a CSV file |
| `/quit` | leave |

## Protocol

Each message is one line of JSON (UTF-8) ending in a newline.

| Message | Direction | Fields |
|---|---|---|
| JOIN | client to server | name |
| WELCOME / REFUSED | server to client | text |
| MSG, ALERT | both | text (the server adds sender) |
| PM | both | to, text (the server adds sender) |
| LIST / USERS | request / reply | users |
| PING / PONG | request / reply | id |
| KEEP | client to server | none, sent every 10 seconds |
| QUIT | client to server | none |
| INFO, ERROR | server to client | text |

A client that is silent for 30 seconds is treated as lost.
