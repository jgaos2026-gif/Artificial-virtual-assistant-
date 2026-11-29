"""Small local IPC client for the OASIS development runtime."""
from __future__ import annotations
import json
import socket
from pathlib import Path
from typing import Any


def request(socket_path: str | Path, session_file: str | Path, action: str) -> dict[str, Any]:
    token = Path(session_file).read_text(encoding="utf-8").strip()
    if not token:
        raise RuntimeError("runtime session credential is empty")
    payload = json.dumps({"token": token, "action": action}, separators=(",", ":")).encode() + b"\n"
    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    client.settimeout(3.0)
    try:
        client.connect(str(socket_path))
        client.sendall(payload)
        data = b""
        while b"\n" not in data and len(data) <= 65536:
            part = client.recv(4096)
            if not part:
                break
            data += part
        if not data or len(data) > 65536:
            raise RuntimeError("OASIS IPC returned no valid response")
        result = json.loads(data.split(b"\n", 1)[0])
        if not isinstance(result, dict):
            raise RuntimeError("OASIS IPC response must be an object")
        return result
    finally:
        client.close()
