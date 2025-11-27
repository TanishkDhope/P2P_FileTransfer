import socket
import os

client=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('localhost', 8080))

file_path='file_to_send.txt'
file_name = os.path.basename(file_path)
file_size = os.path.getsize(file_path)

print(f"Sending file: {file_name} ({file_size} bytes)")

# 1. send file name + newline   
client.sendall(file_name.encode() + b"\n")

# 2. send file size + newline
client.sendall(str(file_size).encode() + b"\n")

with open(file_path, 'rb') as file:
    while True:
        chunk = file.read(4096)
        if not chunk:
            break
        client.sendall(chunk)
client.close()
print("File sent successfully.")
