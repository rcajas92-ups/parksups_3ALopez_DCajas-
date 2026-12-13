# ParkUPS - Entregable 3: Servicios Distribuidos con Contenedores

Sistema distribuido para el registro de movimientos vehiculares y control de ocupación en tiempo real de las zonas de parqueo de la Universidad Politécnica Salesiana (Sede Guayaquil), contenerizado y orquestado con Docker Compose.

## Integrantes
* Adrian López
* Dylan Cajas

## Arquitectura de Servicios

* **`db` (`postgres:16-alpine`):** Base de datos PostgreSQL persistente en el volumen `parkups-data` (`5432/tcp` interno).
* **`central` (`python:3.12-slim`):** Servidor central concurrente (`5000/tcp` garitas, `5001/tcp` admin publicado, `6000/udp` panel publicado).
* **`garita` (`python:3.12-slim`):** Clientes de control de acceso escalables horizontalmente.
* **`panel` (`python:3.12-slim`):** Monitor de ocupación en tiempo real vía UDP.
* **`admin` (`python:3.12-slim`):** Cliente CLI administrativo bajo demanda (`profile: tools`).

## Requisitos Previos

* Docker Engine y Docker Compose v2.
* Python 3.12+ (opcional, solo para clientes externos en el host).

## Comandos de Ejecución y Operación

```bash
# 1. Preparar variables de entorno y levantar todo el sistema desde cero
cp .env.example .env
docker compose up -d --build
docker compose ps

# 2. Monitoreo de logs, consumo de recursos y red interna
docker compose logs -f panel
docker stats --no-stream
docker network inspect parkups_e3_parkups-net

# 3. Escalado horizontal de garitas (subir a 3 y bajar a 2 instancias)
docker compose up -d --scale garita=3
docker compose up -d --scale garita=2

# 4. Comandos administrativos dentro de Docker
docker compose run --rm admin CONSULTAR
docker compose run --rm admin CONSULTAR B
docker compose run --rm admin CAPACIDAD B 20
docker compose run --rm admin BLOQUEAR A
docker compose run --rm admin DESBLOQUEAR A
docker compose run --rm admin HISTORIAL 10

# 5. Clientes externos ejecutados desde el host (fuera de Docker)
python -m panel.panel --host localhost --port-udp 6000
python -m administrador.administrador --host localhost --port-admin 5001

# 6. Pruebas de resiliencia y persistencia de datos
docker compose restart central
docker compose down
docker compose up -d
docker compose run --rm admin HISTORIAL 10

# 7. Detener y limpiar completamente contenedores y volúmenes
docker compose down -v

   
