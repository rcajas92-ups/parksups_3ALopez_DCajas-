import socket
import json
import argparse
import os

def main():
    parser = argparse.ArgumentParser(description="Panel de Ocupación UDP ParkUPS")
    parser.add_argument("--host", default=os.getenv("CENTRAL_HOST", "central"))
    parser.add_argument("--port-udp", type=int, default=int(os.getenv("PORT_UDP", 6000)))
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5.0)
    
    def suscribir():
        sock.sendto(json.dumps({"tipo": "SUSCRIBIR"}).encode('utf-8'), (args.host, args.port_udp))

    suscribir()

    ultimo_seq = 0
    perdidos = 0
    descartados = 0

    print(f"Suscrito a {args.host}:{args.port_udp}. Esperando actualizaciones...")

    while True:
        try:
            data, _ = sock.recvfrom(4096)
        except socket.timeout:
            print("[UDP] Sin respuesta del central. Renovando suscripción...")
            suscribir()
            continue

        msg = json.loads(data.decode('utf-8'))
        if msg.get("tipo") != "ESTADO":
            continue

        seq = msg.get("seq", 0)
        if seq < ultimo_seq and ultimo_seq - seq > 5:
            ultimo_seq = 0

        if seq <= ultimo_seq:
            descartados += 1
            continue

        if ultimo_seq > 0 and seq > ultimo_seq + 1:
            perdidos += (seq - ultimo_seq - 1)

        ultimo_seq = seq
        print("\n==========================================")
        print("      PANEL DE OCUPACIÓN - PARKUPS        ")
        print("==========================================")
        print(f"Seq actual: {seq} | Perdidos: {perdidos} | Atrasados descartados: {descartados}\n")
        print("ESPACIOS LIBRES POR ZONA:")
        for z, libres in msg.get("zonas", {}).items():
            print(f"  - Zona {z}: {libres} espacios libres")

        print("\nESTADO DE GARITAS:")
        for g, est in msg.get("garitas", {}).items():
            print(f"  - {g}: {est}")
        print("==========================================")

if __name__ == "__main__":
    main()