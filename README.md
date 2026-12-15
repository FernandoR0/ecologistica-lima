# EcoLogística Lima

**Optimizador de rutas sostenibles de última milla para DistriRápido S.A.C. en San Juan de Lurigancho, El Agustino,
Santa Anita y Ate (Lima Este)**

Taller de Proyectos 2 - Ingeniería de Sistemas e Informática · Universidad Continental · Evaluación sustitutoria
2026-10 · Docente: Daniel Gamarra Moreno

| Estudiante | Fernando Rodrigo Chaupis Espinoza |
|---|---|

## Contenido

1. [Problema](#problema)
2. [Solución](#solución)
3. [Resultados](#resultados)
4. [Estructura del repositorio](#estructura-del-repositorio)
5. [Instalación y ejecución](#instalación-y-ejecución)
6. [Pruebas](#pruebas)
7. [Documentación (`/doc`)](#documentación)
8. [Tecnologías](#tecnologías)

## Problema

DistriRápido reparte con 15 camionetas, en su mayoría diésel, a bodegas, mercados y pequeños comercios de cuatro
distritos de Lima Este. Las rutas se arman a mano: el 22 % de las entregas llega fuera de horario, la flota emite unas
3,5 t de CO₂ al mes y el combustible y el mantenimiento son el 35 % del costo. A eso se suman la congestión de la Av.
Próceres y la Av. Fernando Belaúnde Terry, las calles sin pavimentar en los cerros de SJL, la neblina de invierno, las
zonas con robos y la restricción vehicular por placa.

## Solución

1. Registro de flota, conductores, clientes y pedidos, con ubicación por buscador o en el mapa (solo dentro de Lima Este).
2. **Motor VRPTW + Green VRP con Búsqueda Tabú** (Google OR-Tools) que respeta capacidad, ventanas horarias, jornada de
   8 h con descanso, regla de placa, Centro Histórico, calles sin pavimentar (solo vehículos ≤ 1 000 kg), zonas de
   riesgo y sensibles, neblina de junio a setiembre y hora punta.
3. Mapa con los tramos coloreados por congestión, los distritos y las zonas de Lima.
4. Re-optimización ante tráfico, accidentes, vías cerradas, neblina, zonas inseguras, averías, pedidos nuevos o
   cancelaciones; **el conductor la dispara desde su celular con un botón**.
5. Dashboard, reporte PDF con costo del ciclo de vida, créditos de carbono, meta de cero neto y plan de compensación
   con proyectos de Lima.
6. Administración: usuarios y roles, parámetros del motor, regla de placa, **zonas dibujadas en el mapa** y bitácora.

## Resultados

| Indicador | Resultado | Meta |
|---|--:|--:|
| RF-01 a RF-07 implementados | 7 de 7 (100 %) | ≥ 70 % |
| 150 pedidos y 15 vehículos | 29,4 s (máximo de 5 corridas) | ≤ 45 s |
| Re-optimización (100 pedidos, 14 vehículos) | 9,2 s | < 30 s |
| Km y CO₂ frente a la ruta sin optimizar (datos de Lima) | -22,7 % y -28,5 % | — |
| Pruebas | 99 backend · 108 frontend · 28 E2E, todas aprobadas | — |
| Cobertura | 95 % backend · 98,7 % frontend | ≥ 80 % |

## Estructura del repositorio

```
backend/     API REST (FastAPI), motor de optimización y pruebas (pytest)
frontend/    Aplicación web (React + TypeScript + Vite), pruebas (Vitest) y E2E (Playwright)
doc/         Toda la documentación del proyecto (análisis, diseño, MVP, manuales, pruebas y presentación)
.github/     Integración continua (lint, pruebas y E2E en 3 navegadores)
docker-compose.yml, render.yaml, .devcontainer/
```

## Instalación y ejecución

Requisitos: Python 3.12 y Node.js 22 (o Docker Desktop).

**Con Docker**

```bash
cp .env.example .env
docker compose up --build        # API en http://localhost:8000/docs · web en http://localhost:5173
```

**Sin Docker**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate           # Linux / Mac: source .venv/bin/activate
pip install -r requirements-dev.txt   # incluye pytest y ruff; solo la API: requirements.txt
python -m app.seed               # tablas y datos de demostración de Lima (--reiniciar borra y recarga)
uvicorn app.main:app --reload    # http://localhost:8000/docs (Swagger)
```

```bash
cd frontend
npm ci
npm run dev                      # http://localhost:5173
```

Usuarios de demostración:

| Rol | Correo | Contraseña |
|---|---|---|
| ADMIN | admin@ecologistica.pe | Admin123* |
| PLANIFICADOR | planificador@ecologistica.pe | Plan123* |
| CONDUCTOR | conductor@ecologistica.pe | Cond123* |
| AUDITOR | auditor@ecologistica.pe | Audi123* |

## Pruebas

```bash
cd backend && pytest --cov=app                       # 99 pruebas
cd backend && python -m scripts.prueba_carga 30 5    # rendimiento: 150 pedidos / 15 vehículos
cd backend && python -m scripts.roi_gnv              # ROI de migrar la flota a GNV
cd frontend && npm test -- --coverage                # 108 pruebas
cd frontend && npx playwright test                   # 28 pruebas E2E por navegador
```

## Documentación

Índice completo en **[doc/README.md](doc/README.md)**:

| Entregable | Carpeta |
|---|---|
| a. Requerimientos y factibilidad (ROI GNV, presupuesto) | [doc/01 Analisis de requerimientos](doc/01%20Analisis%20de%20requerimientos) |
| b. Arquitectura, UML, base de datos y prototipos | [doc/02 Diseno de la solucion](doc/02%20Diseno%20de%20la%20solucion) |
| c. MVP | [doc/03 Implementacion del MVP](doc/03%20Implementacion%20del%20MVP) |
| d. Manuales, API (Swagger) y código | [doc/04 Documentacion tecnica](doc/04%20Documentacion%20tecnica) |
| e. Plan, casos y resultados de pruebas | [doc/05 Pruebas](doc/05%20Pruebas) |
| f. Presentación | [doc/06 Presentacion](doc/06%20Presentacion) |

## Tecnologías

| Capa | Tecnología |
|---|---|
| Frontend | React 19, TypeScript, Vite, Leaflet + OpenStreetMap |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2, ReportLab |
| Optimización | Google OR-Tools: VRPTW + Green VRP con Búsqueda Tabú |
| Base de datos | PostgreSQL 16 (SQLite en desarrollo y pruebas) |
| Seguridad | JWT, bcrypt, roles, bloqueo por intentos fallidos, bitácora |
| Calidad | pytest, Vitest, Playwright, axe-core, Ruff, ESLint, GitHub Actions |

## Licencia

MIT
