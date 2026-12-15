[← Índice de documentación](../README.md)

# Documentación del código

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |
| Autor | Fernando Rodrigo Chaupis Espinoza |

El código lleva *docstrings* en español en módulos, clases y funciones públicas, con el requisito o la restricción que
atiende (por ejemplo, `RES-12`). Este documento es el mapa para encontrar cada cosa.

---

## 1. Estructura del repositorio

```
backend/                     API y motor (Python 3.12)
  app/
    main.py                  FastAPI: middlewares (auditoría, GZip, ETag, caché), routers, /api/health
    db.py                    motor de SQLAlchemy y sesión
    models.py                tablas (14)
    schemas.py               validación de entrada y salida (Pydantic), rangos de Lima
    seed.py                  datos de demostración de Lima Este
    core/                    config (variables de entorno), security (JWT, bcrypt), tiempo (hora de Lima), cache
    api/
      deps.py                usuario actual y roles (require_roles)
      paginacion.py          parámetros pagina/limite y cabecera X-Total-Count
      routers/               auth, gestion (vehículos, conductores, clientes, pedidos), rutas, indicadores, admin, encuesta
    optimization/            motor puro, sin base de datos ni HTTP
      vrptw.py               modelo VRPTW + Green VRP y Búsqueda Tabú (OR-Tools)
      geo.py                 Haversine, punto en polígono, cruce de tramos, hora punta
      emisiones.py           factores de CO₂ por combustible
    services/
      planificacion.py       planificar y reoptimizar: de la base al motor y de vuelta
      trafico.py             tráfico en tiempo real con Google Maps Routes API (RF-03)
      indicadores.py         dashboard, sostenibilidad, ciclo de vida, compensación
      reporte_pdf.py         reporte PDF (ReportLab)
      sus.py                 cálculo SUS
    data/distritos.json      límites de SJL, El Agustino, Santa Anita y Ate (OpenStreetMap)
  scripts/
    prueba_carga.py          rendimiento: 150 pedidos / 15 vehículos y re-optimización
    roi_gnv.py               ROI de migrar la flota a GNV
    servidor_e2e.py          API con base aislada para Playwright
  tests/                     pytest (99 pruebas)
frontend/                    SPA (React 19 + TypeScript + Vite)
  src/
    api.ts                   cliente HTTP, tipos y manejo de errores
    auth.tsx                 sesión y roles
    offline.ts               cola de entregas sin conexión
    components/              Layout, MapaRutas, SelectorUbicacion, ZonasMapa, CrudPage
    pages/                   Login, Paneles (dashboard y sostenibilidad), Gestion, Rutas, MiRuta, Administracion, Encuesta
  public/sw.js               service worker (modo sin conexión)
  e2e/                       Playwright (28 pruebas por navegador)
doc/                         documentación del examen (este directorio)
docker-compose.yml           PostgreSQL + API + frontend
```

## 2. Motor de optimización (`backend/app/optimization/vrptw.py`)

| Elemento | Descripción |
|---|---|
| `Instancia` | Entrada pura: depósito, pedidos (`PedidoNodo`), vehículos (`VehiculoRecurso`), velocidades, peso del CO₂ y zonas (riesgo, sensibles, neblina) con la bandera `invierno` |
| `resolver(inst, limite_segundos)` | Arma el modelo de OR-Tools (`_Modelo`), lo resuelve y devuelve un `Plan`. Usa 70 % del límite en la búsqueda principal y el resto en hasta 2 reparaciones de jornada |
| Costo del arco (función objetivo) | `1000 × km × (1 + peso_co2 × emisión_vehículo / emisión_máxima) × riesgo × sensible × neblina + peso_tiempo × minutos (viaje con hora punta + servicio)`, uno por vehículo. Combustible y CO₂ son proporcionales a los km del vehículo; `peso_tiempo = 70` ≈ sueldo del conductor por minuto frente al costo por km |
| `velocidad_media_kmh` | Velocidad media armónica de la jornada de cada vehículo con el perfil de hora punta (15 km/h de 7:00 a 9:00 y de 17:00 a 20:00, 25 km/h el resto). Es la velocidad que usa la búsqueda para el tiempo de viaje |
| Penalidades | Por minuto de retraso sobre la ventana (`SetCumulVarSoftUpperBound`) y por pedido no atendido según prioridad |
| Dimensiones | `Peso` y `Volumen` (capacidad), `Tiempo` (ventanas, jornada y hora de inicio de cada conductor) |
| Restricciones duras | Capacidad, jornada, Centro Histórico (vehículos permitidos), vías sin pavimentar (`CAPACIDAD_MAX_SIN_PAVIMENTAR_KG = 1000`) |
| Ventanas horarias | Blandas: se puede llegar tarde hasta un máximo con una penalidad por minuto (`penalidad_tardanza_min`); la parada queda marcada `fuera_ventana` |
| Prioridad | Penalidad por dejar un pedido sin asignar: mayor para EXPRESS y perecederos |
| Metaheurística | Solución inicial `PATH_CHEAPEST_ARC` y mejora con `TABU_SEARCH` hasta el límite de tiempo |
| `_simular` | Recalcula las horas minuto a minuto con la velocidad de hora punta, la neblina (+25 % de 6:00 a 8:00) y el descanso de 60 min cada 240 min |
| Salida justo a tiempo | Si la primera parada obliga a esperar, la salida se retrasa (de 5 en 5 min) mientras la simulación no agregue llegadas fuera de ventana ni pase la jornada |
| Reparación de jornada | Si una ruta simulada supera la jornada del conductor, se recorta el tope de ese vehículo por el exceso y se vuelve a resolver (máx. 2 veces) |
| `services/trazado.py` | Trazado por calles con OSRM y rutas alternas más seguras: si un tramo cruza una zona de riesgo pide alternativas y toma la que menos pasa por ella sin alargar más de 50 %; sin OSRM dibuja líneas rectas |

Constantes relevantes:

```python
CAPACIDAD_MAX_SIN_PAVIMENTAR_KG = 1000   # RES-12
NEBLINA_DESDE_MIN, NEBLINA_HASTA_MIN = 360, 480   # 6:00 a 8:00 (RES-11)
DEMORA_NEBLINA = 1.25
```

## 3. Flujo de una planificación

1. `api/routers/rutas.py::optimizar` valida el rol y llama a `services/planificacion.py::planificar`.
2. `planificar` libera las rutas que aún no salieron, toma los pedidos PENDIENTES y la flota disponible
   (`_flota_disponible`: excluye placas restringidas del día y vehículos en reparto).
3. `_nodos` convierte cada pedido en `PedidoNodo`, marcando si está en el Centro o en una vía sin pavimentar.
4. `_instancia` suma las zonas y la bandera de invierno (`MESES_NEBLINA = (6, 7, 8, 9)`).
5. `vrptw.resolver` aplica la Búsqueda Tabú y luego llama a `services/trafico.py::consultor`, que pide a Google Routes
   API (`TRAFFIC_AWARE`) el tiempo con tráfico de cada tramo de todas las rutas en paralelo. Los tramos con dato usan
   ese tiempo y su color de congestión; los demás, el perfil de hora punta.
6. `vrptw.resolver` devuelve el plan; `_resolver` lo guarda como `Ruta` y `Parada` con su CO₂ y su línea base
   (ruta secuencial).

7. Al abrir el mapa, el frontend pide `GET /api/rutas/{id}/trazado` (`services/trazado.py`) para dibujar cada tramo por
   las calles y mostrar las alternas más seguras.

`reoptimizar` sigue el mismo camino con las paradas pendientes de una ruta, desde la ubicación de la última entrega.

## 4. Convenciones

| Tema | Regla |
|---|---|
| Idioma | Nombres de dominio y mensajes en español; palabras reservadas y librerías en inglés |
| Estilo Python | Ruff (`ruff check`), líneas de 120, tipado con anotaciones |
| Estilo TypeScript | ESLint + `tsc -b` en modo estricto |
| Capas | Routers sin lógica de negocio; servicios con la lógica; motor sin dependencias de base de datos |
| Pruebas | Cada requisito tiene pruebas con su código en el nombre o el docstring |
| Commits | Conventional Commits (`feat`, `fix`, `docs`, `test`) |
| Secretos | Solo en variables de entorno; `.env` no se versiona |

## 5. Cómo generar la documentación de referencia

| Qué | Cómo |
|---|---|
| API | Swagger en `/docs`, ReDoc en `/redoc` y [openapi.json](openapi.json) |
| Python | `python -m pydoc -b` desde `backend/` abre la documentación de los módulos y sus docstrings en el navegador |
| Modelo físico | [modelo_fisico_postgresql.sql](../02%20Diseno%20de%20la%20solucion/modelo_fisico_postgresql.sql) |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Mapa del código y del motor de optimización |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
