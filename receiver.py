import socket

server=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('localhost', 8080))
server.listen(1)

print("Server is listening on port 8080...")
conn, addr=server.accept()
print(f"Connection established with {addr}")

# 1. receive filename
file_name=b""
while not file_name.endswith(b"\n"):
    file_name += conn.recv(1)
file_name = file_name.decode().strip()

# 2. receive filesize
file_size_bytes = b""
while not file_size_bytes.endswith(b"\n"):
    file_size_bytes += conn.recv(1)
file_size = int(file_size_bytes.decode().strip())

# 3. receive file data exactly file_size bytes
received = 0
with open(file_name, "wb") as file:
    while received < file_size:
        chunk = conn.recv(4096)
        if not chunk:
            break
        file.write(chunk)
        received += len(chunk)
conn.close()
server.close()
print(f"Received file: {file_name} ({file_size} bytes)")