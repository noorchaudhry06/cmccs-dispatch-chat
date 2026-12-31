# Wireshark capture

Filter used: tcp.port == 5075

## Handshake (lines 1 to 3)

## Chat message (line 8)

## Closing (lines 16 to 18)

## Handshake (lines 1 to 3)
Noor's laptop sent SYN to ask for a connection. The server answered with SYN-ACK, and Noor's laptop replied with ACK. After these 3 packets the connection was open.

## Chat message (line 8)
This packet carried 43 bytes from Noor's laptop to port 5075. The text "Hello from Noor" can be read in the packet, because our chat is not encrypted.

## Closing (lines 16 to 18)
After /quit, the server sent FIN and Noor's laptop replied with ACK. Noor's laptop then sent RST because the program exited straight away.
