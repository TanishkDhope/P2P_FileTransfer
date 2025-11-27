import socket
import time
import sys


if len(sys.argv) != 4:
    print("Usage: python peer.py <coord_ip> <coord_port> <local_udp_port>")
    sys.exit(1)

COORD_IP = sys.argv[1]              #Coordinator IP address
COORD_PORT = int(sys.argv[2])       #Coordinator port
LOCAL_PORT = int(sys.argv[3])       #Local UDP port
FILE_PATH = "file_to_send.txt"      #File to send


def register_peer():

    #Registers this peer with the coordinator and keeps polling
    peer = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    peer.bind(("0.0.0.0", LOCAL_PORT))
    peer.settimeout(1)

    #Poll coordinator for peer list
    while True:
        peer.sendto(b"REGISTER", (COORD_IP, COORD_PORT))

        try:
            data, addr = peer.recvfrom(2048)

        except socket.timeout:
            continue

        # Decode list of peers from coordinator
        peers = [p.strip() for p in data.decode().split("\n") if p.strip()]
        print("[REGISTER] Known peers:", peers)

        # Look for another peer
        for p in peers:
            # ignore messages that aren't "ip port" format
            if " " not in p:
                continue
            ip, port = p.split(" ")
            port = int(port)

            if port != LOCAL_PORT:   # ignore myself
                print(f"[MATCH] Matched peer: {ip}:{port}")
                return peer, ip, port

        time.sleep(1)


def punch_hole(sock, remote):

    #Attempts UDP hole punching.
    sock.settimeout(0.5)
    print(f"[PUNCH] Starting hole punching to {remote} ...")

    for i in range(20):
        sock.sendto(b"PUNCH", remote)

        try:
            data, addr = sock.recvfrom(2048)
            if data == b"PUNCH":
                print(f"[PUNCH] Hole punched with {addr}")
                return True
        except socket.timeout:
            pass

        time.sleep(0.1)

    print("[PUNCH] Punch failed.")
    return False


def send_file():

    #1 Register Peer
    sock, rip, rport = register_peer()
    remote = (rip, rport)

    #2 Punch Hole
    if punch_hole(sock, remote):
        print("[FILE] READY to send file.")

        #3 Send READY signal
        sock.sendto(b"READY", remote)

        #4 Send file data
        with open(FILE_PATH, "rb") as f:
            while True:
                chunk = f.read(1024)
                if not chunk:
                    break
                sock.sendto(chunk, remote)
                time.sleep(0.01)  # slight delay to avoid overwhelming the network
        print("[FILE] File sent successfully.")

    else:
        print("[FILE] Punching failed.")


def receive_file():

    #1 Register Peer
    sock, rip, rport = register_peer()
    remote = (rip, rport)

    #2 Punch Hole
    if punch_hole(sock, remote):
        print("[FILE] Hole punched. Waiting for READY signal...")

        #3 Wait for READY signal
        data, addr = sock.recvfrom(2048)
        print("[FILE] Got:", data)

        if data == b"READY":
            print("[FILE] READY to receive file.")

            #4 Receive file data
            with open("received_file.txt", "wb") as f:
                while True:
                    try:
                        chunk, addr = sock.recvfrom(2048)
                        if not chunk:
                            break
                        f.write(chunk)
                    except socket.timeout:
                        break
            print("[FILE] File received successfully.")
    else:
        print("[FILE] Punching failed.")


if __name__ == "__main__":
    mode = input("Enter 's' to send a file or 'r' to receive a file: ").strip().lower()

    if mode == 's':
        send_file()
    elif mode == 'r':
        receive_file()
    else:
        print("Invalid option. Please enter 's' or 'r'.")
