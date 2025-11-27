**P2P File Transfer (UDP hole punching)**

Simple peer-to-peer file-transfer demo using UDP and a lightweight coordinator for NAT traversal (hole punching).

**Repository Files**:

- `co_ordinator.py`: UDP coordinator (listens on port `3478`) that registers peers and returns the list of known peers.
- `peer.py`: Peer client that registers with the coordinator, performs UDP hole punching, and can send or receive `file_to_send.txt`.
- `file_to_send.txt`: Example file to send (place your file here).
- `received_file.txt`: File written by the receiver when a transfer completes.

**Quick Overview**

- **Coordinator role**: Runs on a publicly reachable endpoint. Peers send a `REGISTER` UDP packet to it and receive a newline-separated list of peer endpoints in the form `ip port`.
- **Peer role**: Registers with the coordinator, finds another peer, attempts UDP hole punching by exchanging `PUNCH` messages, then the sender sends a `READY` signal followed by the raw file bytes.

**How UDP Hole Punching Works (brief)**

- Both peers contact the coordinator first; the coordinator learns each peer's public IP and NAT-mapped port.
- The coordinator shares the peers' public endpoints with each other.
- Each peer starts sending periodic UDP packets (`PUNCH`) to the other's public endpoint. When NATs create matching mappings and allow the packets, the peers receive each other's `PUNCH` and know the path is open.
- Once the path is open the sender sends `READY` and streams file chunks over UDP.

Important caveats:

- UDP hole punching success depends on NAT type. Symmetric NATs and some carrier-grade NATs often break hole punching.
- Ensure UDP is allowed through firewalls on all hosts and the coordinator is reachable.

**Run (PowerShell examples)**

1. Start the coordinator (default binds to `0.0.0.0:3478`):

```powershell
python .\co_ordinator.py
```

2. Start two peers (on same or different machines). Each peer needs: `coord_ip coord_port local_udp_port`.

# On the sender machine (or same machine different ports):

```powershell
python .\peer.py 127.0.0.1 3478 5001
# When prompted enter: s
```

# On the receiver machine (or same machine different ports):

```powershell
python .\peer.py 127.0.0.1 3478 5002
# When prompted enter: r
```

Notes:

- Replace `127.0.0.1` with the coordinator's public IP when running across the Internet.
- `peer.py` will prompt: enter `s` to send or `r` to receive.
- The sender reads `file_to_send.txt` from the repository root and the receiver writes to `received_file.txt`.

**Example local test (single machine)**

- Start coordinator in one PowerShell tab.
- Start a sender using local port `5001` and a receiver using local port `5002` in separate tabs as shown above. This demonstrates the logic even without real NAT traversal.

**Troubleshooting**

- If peers never match: verify the coordinator is running and reachable at the IP/port you passed to `peer.py`.
- If `PUNCH` packets never succeed: check host firewalls (allow UDP) and router NAT types. Try testing on the same LAN or use port forwarding on the router.
- If the file transfer stalls or is incomplete: UDP is unreliable — packet loss may occur. This demo does not implement retransmission or sequencing; it's intended as a simple proof-of-concept.

**Tips & Next Steps**

- To make transfers reliable: add sequence numbers, acknowledgements, retransmissions, and integrity checks (e.g., checksums).
- To support larger or concurrent transfers: implement chunking with ordering, checksums, and resume support.
- To replace the coordinator: use a simple web/UDP service that authenticates peers and helps discover them.

**License**

- This project is provided as-is for learning and experimentation.

**Contact / Contribution**

- Open issues or pull requests with fixes, NAT-handling improvements, or features.
