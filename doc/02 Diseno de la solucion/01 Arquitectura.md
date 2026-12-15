[← Índice de documentación](../README.md)

# Arquitectura del sistema

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

---

## 1. Contexto (C4 nivel 1)

```mermaid
flowchart LR
    plan([Planificador de DistriRápido])
    cond([Conductor])
    admin([Administrador])
    audi([Auditor ambiental])
    sis[["EcoLogística Lima<br/>Planifica rutas sostenibles,<br/>las muestra en el mapa y mide el CO₂"]]
    osm[(OpenStreetMap<br/>mapa base y geocodificación)]
    nav[(App de navegación<br/>del celular)]
    plan -- "registra pedidos, genera y re-optimiza rutas" --> sis
    cond -- "ve su ruta, marca entregas, reporta problemas" --> sis
    admin -- "usuarios, parámetros, zonas" --> sis
    audi -- "consulta indicadores y bitácora" --> sis
    sis -- "mosaicos y búsqueda de direcciones" --> osm
    cond -- "Cómo llegar" --> nav
```

## 2. Contenedores (C4 nivel 2)

```mermaid
flowchart TB
    subgraph Navegador["Navegador / celular"]
        spa["SPA React + TypeScript (Vite)<br/>Leaflet · modo conductor · service worker"]
    end
    subgraph Nube["Nube"]
        cdn["CDN estática<br/>(frontend compilado)"]
        lb["Balanceador HTTPS"]
        api1["API FastAPI (réplica 1)"]
        api2["API FastAPI (réplica N)"]
        worker["Trabajadores del motor<br/>OR-Tools · Búsqueda Tabú<br/>(una partición por distrito)"]
        db[("PostgreSQL 16")]
    end
    spa -- "HTML/JS/CSS" --> cdn
    spa -- "REST JSON + JWT" --> lb
    lb --> api1 & api2
    api1 & api2 -- "SQLAlchemy" --> db
    api1 & api2 -- "plan grande (fase 2)" --> worker
    worker --> db
```

| Contenedor | Tecnología | Responsabilidad |
|---|---|---|
| SPA | React 19, TypeScript, Vite, Leaflet 1.9 | Pantallas por rol, mapa, modo conductor, funcionamiento sin conexión |
| API | Python 3.12, FastAPI, Pydantic, SQLAlchemy | Autenticación, validación, reglas de negocio, reportes PDF |
| Motor | Google OR-Tools (Búsqueda Tabú) | VRPTW + Green VRP con las restricciones de Lima |
| Base de datos | PostgreSQL (SQLite en desarrollo y pruebas) | Datos de flota, pedidos, rutas, zonas georreferenciadas y auditoría |

En el MVP el motor corre dentro del proceso de la API (llamada síncrona con límite de tiempo). Los trabajadores
separados son la evolución para RNF-04.

## 3. Componentes del backend (C4 nivel 3)

```mermaid
flowchart LR
    subgraph api["app/api (routers)"]
        r1[auth] --- r2[gestion: vehículos, conductores, clientes]
        r3[pedidos] --- r4[rutas]
        r5[indicadores] --- r6[admin: configuración, zonas, auditoría]
    end
    subgraph serv["app/services"]
        s1[planificacion<br/>planificar · reoptimizar]
        s2[indicadores<br/>dashboard · TCO · compensación]
        s3[reporte_pdf]
        s4[trazado<br/>calles y alternas seguras]
        s5[trafico<br/>Google Routes API]
    end
    subgraph opt["app/optimization (sin BD ni HTTP)"]
        o1[vrptw<br/>modelo y Búsqueda Tabú]
        o2[geo<br/>distancias · polígonos · hora punta]
        o3[emisiones<br/>factores de CO₂]
    end
    m[(app/models<br/>SQLAlchemy)]
    r4 --> s1 --> o1 --> o2 & o3
    s1 --> s5
    r4 --> s4 -->|HTTP| osrm[(OSRM<br/>OpenStreetMap)]
    r5 --> s2 --> s3
    s1 & s2 --> m
```

La capa `optimization` es **pura**: recibe una `Instancia` y devuelve un `Plan`. Así el motor se prueba sin base de datos
y se puede mover a un trabajador aparte sin cambiar su código.

## 4. Decisiones de arquitectura

| Decisión | Alternativas | Motivo |
|---|---|---|
| Búsqueda Tabú (OR-Tools) | Algoritmo genético, recocido simulado, colonia de hormigas propios | Maneja ventanas de tiempo, capacidades y vehículos heterogéneos con restricciones duras; la memoria tabú evita ciclos en óptimos locales; implementación probada y de código abierto |
| Costo Green VRP en el arco | Objetivo multiobjetivo por separado | Una sola función de costo: distancia × (1 + peso_CO₂ × emisión relativa) × riesgo × sensible × neblina; el peso del CO₂ es un parámetro del ADMIN |
| Zonas como polígonos en la base | Capas fijas en el código | El ADMIN las dibuja y cambia sin desplegar (RES-09) |
| API sin estado + JWT | Sesiones en servidor | Permite réplicas detrás de un balanceador (RNF-04) |
| SPA con *service worker* | App nativa | Una sola base de código; funciona sin señal en SJL (RNF-06) |
| Leaflet + OpenStreetMap | Google Maps | Sin costo por consulta (RES-06) |

## 5. Escalabilidad a 1 000 pedidos y 50 vehículos (RNF-04)

1. **Réplicas de la API.** No guardan estado: el token viaja en cada petición y el bloqueo de cuentas está en la base.
2. **Partición del problema.** Un VRPTW con 1 000 pedidos en una sola instancia no entra en 45 s. El plan se divide por
   distrito (o por grupos cercanos al depósito) y cada partición, de 150-250 pedidos, se resuelve en paralelo en su
   trabajador con su parte de la flota. Es el tamaño que ya cumple RNF-01.
3. **Base de datos.** Índices en fecha y estado de rutas, pedidos por estado y paradas por ruta (ver el modelo físico).
   Para muchas zonas, migrar los polígonos a PostGIS (`geometry(Polygon, 4326)` con índice GiST).
4. **Frontend en CDN** y respuestas comprimidas.
5. **Expansión territorial** (Los Olivos, Comas, Independencia): solo requiere cargar sus límites distritales y ampliar
   el rango de coordenadas válidas.

## 6. Despliegue

| Entorno | Cómo |
|---|---|
| Local | `docker compose up` (PostgreSQL + API + frontend) o Dev Container |
| Pruebas | GitHub Actions: lint, pytest, vitest, build y Playwright |
| Producción (referencia) | Frontend en Vercel; API y PostgreSQL en Render (`render.yaml`) |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Arquitectura C4, decisiones y plan de escalabilidad |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
