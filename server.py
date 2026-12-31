"""CMCCS Dispatch Chat - server (TCP, port 5075).
Run:  python server.py      Stop: Ctrl + C
Every message is one line of JSON text ending in a newline."""
import json
import os
import re
import socket
import threading
import time

HOST = "0.0.0.0"      # listen on every network card of this laptop
PORT = 5075           # 5000 + X, X = 75
MAX_LINE = 4096       # longest message accepted, in bytes
IDLE_LIMIT = 30       # seconds of silence before a client counts as lost

clients = {}                  # user name -> socket
lock = threading.Lock()       # only one thread changes or sends at a time


def log(text):
    print(time.strftime("[%H:%M:%S]"), text, flush=True)


def send(sock, **message):
    """Send one message. A broken client must never crash the server."""
    try:
        sock.sendall((json.dumps(message) + "\n").encode("utf-8"))
    except OSError:
        pass                  # that client's own thread will remove it


def broadcast(**message):
    with lock:
        for sock in clients.values():
            send(sock, **message)


def register(sock, name):
    """Return an error text, or None if the name was accepted."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{2,15}", name):
        return "Name must be 2-15 letters, numbers, _ or -"
    with lock:
        if name.lower() in (n.lower() for n in clients):
            return f"The name '{name}' is already in use"
        clients[name] = sock
        send(sock, type="WELCOME", text=f"Welcome {name}. Type /help for commands.")
    return None


def handle_message(sock, name, message):
    kind = message.get("type")
    text = str(message.get("text", "")).strip()
    if kind == "KEEP":                       # "I am still here"
        return
    if kind == "PING":                       # used to measure round-trip time
        send(sock, type="PONG", id=message.get("id"))
    elif kind in ("MSG", "ALERT") and text:
        log(f"{kind} from {name}: {text}")
        broadcast(type=kind, sender=name, text=text)
    elif kind == "PM" and text:
        target = str(message.get("to", ""))
        with lock:
            other = clients.get(target)
            if other:
                send(other, type="PM", sender=name, to=target, text=text)
                send(sock, type="PM", sender=name, to=target, text=text)
        if other:
            log(f"PM from {name} to {target}")
        else:
            send(sock, type="ERROR", text=f"No user called '{target}' is online")
    elif kind == "LIST":
        with lock:
            names = sorted(clients)
        send(sock, type="USERS", users=names)
    else:
        send(sock, type="ERROR", text="Message not understood")


def serve_client(sock, address):
    name = None
    reason = "left"
    try:
        sock.settimeout(IDLE_LIMIT)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        reader = sock.makefile("rb")
        while True:
            line = reader.readline(MAX_LINE + 1)
            if not line:                     # the client closed the connection
                break
            if len(line) > MAX_LINE:
                send(sock, type="ERROR", text="Message too long")
                break
            try:
                message = json.loads(line)
                if not isinstance(message, dict):
                    raise ValueError
            except ValueError:
                send(sock, type="ERROR", text="Message not understood")
                continue
            if name is None:                 # the first message must be JOIN
                wanted = str(message.get("name", "")).strip()
                if message.get("type") != "JOIN":
                    send(sock, type="ERROR", text="Join with a name first")
                    continue
                problem = register(sock, wanted)
                if problem:
                    send(sock, type="REFUSED", text=problem)
                    continue
                name = wanted
                log(f"{name} joined from {address[0]}:{address[1]}")
                broadcast(type="INFO", text=f"{name} joined")
            elif message.get("type") == "QUIT":
                break
            else:
                handle_message(sock, name, message)
    except OSError:                          # reset, timeout, Wi-Fi lost
        reason = "lost connection"
    finally:
        if name:
            with lock:
                clients.pop(name, None)
            log(f"{name} {reason}")
            broadcast(type="INFO", text=f"{name} {reason}")
        sock.close()


def my_address():
    """Find this laptop's address on the network (nothing is sent)."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))
        return probe.getsockname()[0]
    except OSError:
        return "unknown (run ipconfig)"
    finally:
        probe.close()


def main():
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    if os.name != "nt":
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind((HOST, PORT))
    except OSError as error:
        print(f"Cannot use port {PORT}: {error}\nIs the server already running?")
        return
    listener.listen()
    listener.settimeout(1)                   # lets Ctrl + C work on Windows
    log(f"CMCCS Dispatch server is running on port {PORT}")
    log(f"Clients should connect to: {my_address()}")
    try:
        while True:
            try:
                sock, address = listener.accept()
            except socket.timeout:
                continue
            threading.Thread(target=serve_client, args=(sock, address), daemon=True).start()
    except KeyboardInterrupt:
        log("Server stopped")
    finally:
        listener.close()


if __name__ == "__main__":
    main()
