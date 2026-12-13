import json
import struct
import socket

def enviar_tcp(sock: socket.socket, payload: dict) -> None:
    """Serializa un diccionario a JSON, añade prefijo de 4 bytes y envía por TCP."""
    data = json.dumps(payload).encode('utf-8')
    header = struct.pack('>I', len(data))
    sock.sendall(header + data)

def recibir_exacto(sock: socket.socket, n_bytes: int) -> bytes | None:
    """Lee exactamente n_bytes del socket TCP."""
    buffer = bytearray()
    while len(buffer) < n_bytes:
        chunk = sock.recv(n_bytes - len(buffer))
        if not chunk:
            return None
        buffer.extend(chunk)
    return bytes(buffer)

def recibir_tcp(sock: socket.socket) -> dict | None:
    """Lee el prefijo de 4 bytes y luego el cuerpo JSON del mensaje TCP."""
    header = recibir_exacto(sock, 4)
    if not header:
        return None
    (longitud,) = struct.unpack('>I', header)
    body = recibir_exacto(sock, longitud)
    if not body:
        return None
    return json.loads(body.decode('utf-8'))