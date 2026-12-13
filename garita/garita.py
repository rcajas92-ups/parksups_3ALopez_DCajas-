import os
import socket
import threading
import json
import time
import random
import string
import argparse
from datetime import datetime
from comun.protocolo import enviar_tcp, recibir_tcp

def generar_placa_ec() -> str:
    letras = ''.join(random.choices(string.ascii_uppercase, k=3))
    numeros = ''.join(random.choices(string.digits, k=4))
    return f"{letras}-{numeros}"

def hilo_latidos(host: str, port_udp: int, garita_id: str, intervalo: float):
    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    while True:
        msg = {"tipo": "LATIDO", "garita": garita_id, "ts": datetime.now().isoformat()}
        try:
            sock_udp.sendto(json.dumps(msg).encode('utf-8'), (host, port_udp))
        except OSError as e:
            print(f"[UDP-LATIDO] Error de envío: {e}")
        time.sleep(intervalo)

def conectar_con_reintentos(host: str, port_tcp: int) -> socket.socket:
    espera = 1
    intento = 0
    while True:
        intento += 1
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((host, port_tcp))
            print(f"[TCP] Conectado al servidor {host}:{port_tcp}")
            return sock
        except OSError as e:
            print(f"[TCP] Intento {intento} fallido ({e}). Reintentando en {espera}s...")
            time.sleep(espera)
            espera = min(espera * 2, 10)

def main():
    default_id = f"G-{socket.gethostname()}"
    parser = argparse.ArgumentParser(description="Simulador de Garita ParkUPS")
    parser.add_argument("--host", default=os.getenv("CENTRAL_HOST", "central"))
    parser.add_argument("--port-tcp", type=int, default=int(os.getenv("PORT_TCP", 5000)))
    parser.add_argument("--port-udp", type=int, default=int(os.getenv("PORT_UDP", 6000)))
    parser.add_argument("--garita", default=os.getenv("GARITA_ID", default_id))
    parser.add_argument("--zona", default=os.getenv("ZONA", "B"), choices=["A", "B", "C"])
    parser.add_argument("--tasa", type=float, default=float(os.getenv("TASA", 12.0)))
    parser.add_argument("--intervalo-latido", type=float, default=float(os.getenv("INTERVALO_LATIDO", 2.0)))
    args = parser.parse_args()

    threading.Thread(
        target=hilo_latidos,
        args=(args.host, args.port_udp, args.garita, args.intervalo_latido),
        daemon=True
    ).start()

    vehiculos_activos = []
    intervalo_eventos = 60.0 / args.tasa
    sock = conectar_con_reintentos(args.host, args.port_tcp)

    while True:
        try:
            if not vehiculos_activos or random.random() < 0.65:
                mov = "ENTRADA"
                placa = generar_placa_ec()
            else:
                mov = "SALIDA"
                placa = random.choice(vehiculos_activos)

            evento = {
                "tipo": "EVENTO",
                "garita": args.garita,
                "zona": args.zona,
                "mov": mov,
                "placa": placa,
                "ts": datetime.now().isoformat(timespec='seconds')
            }

            enviar_tcp(sock, evento)
            resp = recibir_tcp(sock)
            if resp is None:
                raise ConnectionResetError("Servidor cerró la conexión.")

            print(f"[{args.garita}] {mov} {placa} -> {resp}")
            if resp.get("tipo") == "ACK":
                if mov == "ENTRADA":
                    vehiculos_activos.append(placa)
                else:
                    vehiculos_activos.remove(placa)

            time.sleep(intervalo_eventos)

        except (OSError, ConnectionError) as e:
            print(f"[ERROR TCP] Conexión perdida: {e}")
            sock.close()
            sock = conectar_con_reintentos(args.host, args.port_tcp)

if __name__ == "__main__":
    main()