import socket
import sys
from collections import defaultdict
import time

sock=socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 3478))

peers=[]

print("Coordinator is listening on port 3478...")
while True:
    data, addr = sock.recvfrom(2048)
    print(f"Connection established with {addr}")

    if addr not in peers:
        peers.append(addr)
        print(f"Registered peer: {addr}")
    
    payload="\n".join(f"{ip} {port}" for ip, port in peers).encode()
    sock.sendto(payload, addr)


    
    



