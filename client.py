"""CMCCS Dispatch Chat - client (TCP, port 5075).
Run:  python client.py      then type the server's IP address and your name."""
import csv
import json
import socket
import threading
import time

PORT = 5075
HELP = """Commands:
  hello everyone          send a message to everyone
  /pm NAME message        send a private message
  /alert message          send an incident alert to everyone
  /users                  show who is online
  /rtt 20                 measure round-trip time with 20 messages
  /help                   show this list
  /quit                   leave the chat"""

connected = threading.Event()
pong = threading.Event()
send_lock = threading.Lock()
pong_id = None


def send(sock, **message):
    with send_lock:
        sock.sendall((json.dumps(message) + "\n").encode("utf-8"))


def connect():
    """Ask for the server until a connection works."""
    while True:
        host = input("Server IP address: ").strip()
        if not host:
            print("Please type an address, for example 192.168.1.5")
            continue
        try:
            print("Connecting...")
            sock = socket.create_connection((host, PORT), timeout=5)
            sock.settimeout(None)
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            return sock
        except socket.gaierror:
            print("That is not a valid address. Check it and try again.")
        except socket.timeout:
            print("No answer. Check the address, the Wi-Fi and the firewall.")
        except ConnectionRefusedError:
            print("The server is not running. Start server.py and try again.")
        except (OSError, UnicodeError) as error:
            print(f"Could not connect: {error}")


def join(sock, reader):
    """Ask for a name until the server accepts it."""
    while True:
        send(sock, type="JOIN", name=input("Your name: ").strip())
        line = reader.readline()
        if not line:
            raise ConnectionError
        reply = json.loads(line)
        print(reply["text"])
        if reply["type"] == "WELCOME":
            return


def show(message):
    kind = message.get("type")
    now = time.strftime("%H:%M")
    if kind == "MSG":
        print(f"[{now}] {message['sender']}: {message['text']}")
    elif kind == "ALERT":
        print(f"[{now}] *** ALERT from {message['sender']}: {message['text']} ***")
    elif kind == "PM":
        print(f"[{now}] (private) {message['sender']} to {message['to']}: {message['text']}")
    elif kind == "USERS":
        print(f"Online ({len(message['users'])}): {', '.join(message['users'])}")
    elif kind == "INFO":
        print(f"[{now}] - {message['text']}")
    elif kind == "ERROR":
        print(f"Error: {message['text']}")


def receive_loop(reader):
    """Runs in its own thread, so messages arrive while you type."""
    global pong_id
    try:
        for line in reader:
            message = json.loads(line)
            if message.get("type") == "PONG":
                pong_id = message.get("id")
                pong.set()
            else:
                show(message)
    except (OSError, ValueError):
        pass
    if connected.is_set():
        connected.clear()
        print("\nConnection to the server was lost. Press Enter to close.")


def keep_alive(sock):
    """Tell the server every 10 seconds that this client is still here."""
    while connected.is_set():
        time.sleep(10)
        try:
            send(sock, type="KEEP")
        except OSError:
            return


def measure_rtt(sock, count):
    """Send a PING, wait for its PONG, and time it. Repeat."""
    times = []
    for number in range(1, count + 1):
        pong.clear()
        start = time.perf_counter()
        send(sock, type="PING", id=number)
        if pong.wait(3) and pong_id == number:
            times.append((number, (time.perf_counter() - start) * 1000))
            print(f"  message {number}: {times[-1][1]:.2f} ms")
        else:
            print(f"  message {number}: no reply")
        time.sleep(0.2)
    if times:
        values = [ms for _, ms in times]
        print(f"Replies {len(times)}/{count}   min {min(values):.2f} ms   "
              f"average {sum(values) / len(values):.2f} ms   max {max(values):.2f} ms")
        file_name = time.strftime("rtt_%Y%m%d_%H%M%S.csv")
        try:
            with open(file_name, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["message", "rtt_ms"])
                writer.writerows((n, round(ms, 3)) for n, ms in times)
            print(f"Saved in {file_name}")
        except OSError:
            print("(Could not save the file here. Copy the numbers instead.)")


def handle_input(sock, text):
    """Return False when the user wants to leave."""
    command, _, rest = text.partition(" ")
    rest = rest.strip()
    if not text:
        return True
    if len(text) > 500:
        print("Too long. Use 500 characters or fewer.")
    elif command == "/quit":
        send(sock, type="QUIT")
        return False
    elif command == "/help":
        print(HELP)
    elif command == "/users":
        send(sock, type="LIST")
    elif command == "/pm":
        name, _, message = rest.partition(" ")
        if name and message.strip():
            send(sock, type="PM", to=name, text=message.strip())
        else:
            print("Use it like this: /pm Noor Bus 3 is ready")
    elif command == "/alert":
        if rest:
            send(sock, type="ALERT", text=rest)
        else:
            print("Use it like this: /alert Bus 7 has broken down")
    elif command == "/rtt":
        if not rest:
            rest = "20"
        if rest.isascii() and rest.isdigit() and 1 <= int(rest) <= 200:
            measure_rtt(sock, int(rest))
        else:
            print("Use a number from 1 to 200, like this: /rtt 20")
    elif command.startswith("/"):
        print("Unknown command. Type /help")
    else:
        send(sock, type="MSG", text=text)
    return True


def main():
    print("=== CMCCS Dispatch Chat ===")
    sock = None
    try:
        sock = connect()
        reader = sock.makefile("r", encoding="utf-8")
        join(sock, reader)
        connected.set()
        threading.Thread(target=receive_loop, args=(reader,), daemon=True).start()
        threading.Thread(target=keep_alive, args=(sock,), daemon=True).start()
        while connected.is_set():
            text = input().strip()
            if not connected.is_set() or not handle_input(sock, text):
                break
    except (KeyboardInterrupt, EOFError):
        pass
    except OSError:
        print("Connection to the server was lost.")
    finally:
        connected.clear()
        if sock:
            sock.close()
        print("Goodbye.")


if __name__ == "__main__":
    main()
