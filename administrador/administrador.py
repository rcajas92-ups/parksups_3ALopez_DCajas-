import os
import socket
import argparse
from comun.protocolo import enviar_tcp, recibir_tcp

def construir_payload(partes: list[str]) -> dict | None:
    cmd = partes[0].upper()
    if cmd == "CONSULTAR":
        return {"tipo": "ADMIN", "cmd": "CONSULTAR", "zona": partes[1].upper() if len(partes) > 1 else None}
    elif cmd == "CAPACIDAD" and len(partes) == 3:
        return {"tipo": "ADMIN", "cmd": "CAPACIDAD", "zona": partes[1].upper(), "valor": int(partes[2])}
    elif cmd in ("BLOQUEAR", "DESBLOQUEAR") and len(partes) == 2:
        return {"tipo": "ADMIN", "cmd": cmd, "zona": partes[1].upper()}
    elif cmd == "HISTORIAL":
        return {"tipo": "ADMIN", "cmd": "HISTORIAL", "n": int(partes[1]) if len(partes) > 1 else 5}
    return None

def main():
    parser = argparse.ArgumentParser(description="Cliente de Administración ParkUPS")
    parser.add_argument("--host", default=os.getenv("CENTRAL_HOST", "central"))
    parser.add_argument("--port-admin", type=int, default=int(os.getenv("PORT_ADMIN", 5001)))
    parser.add_argument("comando", nargs="*", help="Comando directo opcional (ej: CONSULTAR B)")
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((args.host, args.port_admin))

    if args.comando:
        payload = construir_payload(args.comando)
        if not payload:
            print("Sintaxis incorrecta.")
        else:
            enviar_tcp(sock, payload)
            resp = recibir_tcp(sock)
            print("Respuesta:", resp)
        sock.close()
        return

    print(f"Conectado a administración {args.host}:{args.port_admin}")
    print("Comandos: CONSULTAR [zona] | CAPACIDAD <zona> <n> | BLOQUEAR <zona> | DESBLOQUEAR <zona> | HISTORIAL <n> | SALIR")

    while True:
        linea = input("\nadmin> ").strip()
        if not linea:
            continue
        if linea.upper() == "SALIR":
            break
        payload = construir_payload(linea.split())
        if not payload:
            print("Sintaxis incorrecta.")
            continue

        enviar_tcp(sock, payload)
        resp = recibir_tcp(sock)
        print("Respuesta:", resp)

    sock.close()

if __name__ == "__main__":
    main()