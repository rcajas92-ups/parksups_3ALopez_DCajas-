# parksups_3ALopez_DCajas
# ParkUPS - Entregable 3: Servicios Distribuidos con Contenedores

Sistema distribuido para el registro de movimientos vehiculares y control de ocupación en tiempo real de las zonas de parqueo de la Universidad Politécnica Salesiana (Sede Guayaquil), contenerizado y orquestado con Docker Compose.

## Arquitectura de Servicios

El sistema se despliega sobre una red interna definida por el usuario (`parkups-net`, driver `bridge`) con resolución DNS automática por nombre de servicio:

* **`db` (`postgres:16-alpine`):** Base de datos relacional PostgreSQL con almacenamiento persistente en el volumen `parkups-data` (puerto interno `5432/tcp`).
* **`central` (`python:3.12-slim`):** Servidor central concurrente que gestiona la lógica de negocio y la conexión a PostgreSQL (puertos `5000/tcp` interno para garitas, `5001/tcp` publicado para administración y `6000/udp` publicado para suscripciones de paneles).
* **`garita` (`python:3.12-slim`):** Clientes de control de acceso vehicular escalables horizontalmente.
* **`panel` (`python:3.12-slim`):** Monitor en tiempo real de ocupación por zona y estado de actividad de garitas vía UDP.
* **`admin` (`python:3.12-slim`):** Herramienta CLI bajo demanda (`profile: tools`) para consultar zonas, modificar capacidades, bloquear/desbloquear zonas y revisar el historial.

## Requisitos Previos

* Docker Engine y Docker Compose v2 instalados.
* Python 3.12+ (únicamente para ejecutar clientes externos desde el host fuera de Docker).

## Despliegue en un Solo Comando

1. Copiar la plantilla de variables de entorno:
   ```bash
   cp .env.example .env
