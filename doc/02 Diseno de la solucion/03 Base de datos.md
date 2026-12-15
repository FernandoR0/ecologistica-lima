[← Índice de documentación](../README.md)

# Base de datos georreferenciada

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.0.0 |
| Fecha | 15/12/2026 |
| Motor | PostgreSQL 16 en producción; SQLite en desarrollo y pruebas (mismo modelo con SQLAlchemy) |

---

## 1. Modelo lógico (entidad-relación)

```mermaid
erDiagram
    USUARIOS ||--o| CONDUCTORES : "cuenta de acceso"
    VEHICULOS |o--o{ CONDUCTORES : "asignado"
    CLIENTES ||--o{ PEDIDOS : "solicita"
    VEHICULOS ||--o{ RUTAS : "realiza"
    CONDUCTORES |o--o{ RUTAS : "maneja"
    RUTAS ||--|{ PARADAS : "contiene"
    PEDIDOS ||--o{ PARADAS : "se atiende en"
    PARADAS ||--o| ENTREGAS : "evidencia"
    RUTAS ||--o{ INCIDENTES : "sufre"
    INCIDENTES }o--o| RUTAS : "genera ruta nueva"
    RUTAS |o--o{ RUTAS : "re-optimizada desde"
    USUARIOS |o--o{ AUDITORIA : "registra"
    USUARIOS |o--o{ COMPENSACIONES : "registra"

    CLIENTES {
        int id PK
        string nombre
        string direccion
        string distrito "SJL, El Agustino, Santa Anita, Ate"
        float lat "WGS84, -12.12 a -11.85"
        float lng "WGS84, -77.10 a -76.78"
        string hora_desde
        string hora_hasta
    }
    PEDIDOS {
        int id PK
        string codigo UK
        int cliente_id FK
        float lat
        float lng
        float peso_kg
        string ventana_inicio
        string ventana_fin
        string prioridad
        string estado
    }
    VEHICULOS {
        int id PK
        string placa UK
        string combustible
        float capacidad_kg
        float factor_emision_kg_km
    }
    CONDUCTORES {
        int id PK
        string dni UK
        string categoria_licencia
        float partida_lat
        float partida_lng
    }
    RUTAS {
        int id PK
        date fecha
        int vehiculo_id FK
        float distancia_km
        float co2_kg
        float co2_base_kg
        float partida_lat
        float partida_lng
        string estado
    }
    PARADAS {
        int id PK
        int ruta_id FK
        int pedido_id FK
        int orden
        string hora_llegada
        string congestion
    }
    ZONAS {
        int id PK
        string nombre
        string tipo "DISTRITO, RESTRINGIDA, RIESGO, SENSIBLE, NO_PAVIMENTADA, NEBLINA"
        json poligono "lista de [lat, lng]"
        bool activa
    }
    INCIDENTES {
        int id PK
        int ruta_id FK
        string tipo
        string hora
        int demora_min
    }
```

Tablas independientes: `configuracion` (parámetros del motor y regla de placa, una fila), `respuestas_sus`,
`auditoria`, `compensaciones`.

## 2. Datos georreferenciados

| Dato | Representación | Uso |
|---|---|---|
| Ubicación de clientes y pedidos | `lat`, `lng` en grados decimales WGS84 (EPSG:4326), validados en el rango de Lima Este | Matriz de distancias del motor, marcadores del mapa |
| Punto de partida del conductor | `partida_lat`, `partida_lng` (opcional) | El conductor sale desde su casa (Jorge en Santa Anita, Carlos en Ate) |
| Partida real de la ruta | `rutas.partida_lat`, `partida_lng` | Dibujar el primer tramo y re-optimizar desde ahí |
| Zonas | `zonas.poligono` (JSON con vértices `[lat, lng]`) y `tipo` | Restricciones del motor y capas del mapa |
| Límites distritales | `app/data/distritos.json` (OpenStreetMap), cargados como zonas `DISTRITO` | Capa de referencia del mapa |
| Depósito | Variables `DEPOT_LAT`/`DEPOT_LNG` (SJL, Av. Próceres de la Independencia) | Inicio y fin de las rutas |

**Cálculos espaciales.** La distancia es Haversine × factor vial (1,3 por defecto) y la pertenencia a una zona se
resuelve con *ray casting* sobre el polígono (`app/optimization/geo.py`). Un tramo "cruza" una zona si alguno de los 6 puntos
que se muestrean a lo largo de la línea recta (extremos incluidos) cae dentro del polígono.

## 3. Modelo físico

El DDL completo, generado desde `backend/app/models.py`, está en
[modelo_fisico_postgresql.sql](modelo_fisico_postgresql.sql). Resumen:

| Tabla | Clave | Índices | Restricciones |
|---|---|---|---|
| usuarios | id | correo (único) | — |
| vehiculos | id | placa (único) | — |
| conductores | id | vehiculo_id | dni y usuario_id únicos, FK a vehículos y usuarios |
| clientes | id | nombre | — |
| pedidos | id | codigo (único), cliente_id, estado | FK a clientes |
| rutas | id | fecha, estado, vehiculo_id, conductor_id | FK a vehículos, conductores y a sí misma (ruta_origen_id) |
| paradas | id | ruta_id, pedido_id | FK a rutas y pedidos |
| entregas | id | parada_id (único) | FK a paradas; foto en BYTEA |
| incidentes | id | ruta_id | FK a rutas (origen y nueva), pedidos y usuarios |
| zonas | id | tipo | — |
| configuracion, compensaciones, auditoria, respuestas_sus | id | auditoria: fecha, correo, usuario_id | — |

Los índices responden a las consultas más frecuentes: pedidos pendientes (`estado`), rutas del día (`fecha`), paradas de
una ruta (`ruta_id`) y bitácora por fecha.

## 4. Evolución con PostGIS (para RNF-04)

Con cientos de zonas, la verificación en Python se vuelve lenta. La migración propuesta:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;

ALTER TABLE clientes ADD COLUMN geom geometry(Point, 4326);
UPDATE clientes SET geom = ST_SetSRID(ST_MakePoint(lng, lat), 4326);
CREATE INDEX ix_clientes_geom ON clientes USING GIST (geom);

ALTER TABLE pedidos ADD COLUMN geom geometry(Point, 4326);
UPDATE pedidos SET geom = ST_SetSRID(ST_MakePoint(lng, lat), 4326);
CREATE INDEX ix_pedidos_geom ON pedidos USING GIST (geom);

ALTER TABLE zonas ADD COLUMN geom geometry(Polygon, 4326);
CREATE INDEX ix_zonas_geom ON zonas USING GIST (geom);

-- Pedidos del día que caen en una vía sin pavimentar
SELECT p.codigo
FROM pedidos p JOIN zonas z ON ST_Contains(z.geom, p.geom)
WHERE z.tipo = 'NO_PAVIMENTADA' AND z.activa AND p.estado = 'PENDIENTE';
```

El MVP no la necesita (pocas zonas y SQLite en las pruebas), por eso las columnas `lat`/`lng` se mantienen como fuente
de verdad y `geom` se derivaría de ellas.

## 5. Datos de demostración (`python -m app.seed`)

| Entidad | Cantidad | Detalle |
|---|--:|---|
| Distritos | 4 | SJL, El Agustino, Santa Anita y Ate (polígonos de OSM) |
| Zonas | 6 | Centro Histórico (restringida), Ciudad Satélite y cerros de SJL (riesgo), zona sensible, laderas de SJL (sin pavimentar), zona alta de SJL (neblina) |
| Clientes | 10 | Bodegas, farmacias, restaurantes y mercados de los cuatro distritos |
| Vehículos | 5 | Diésel 1 500 kg, GNV 1 000 kg, eléctrico 600 kg, diésel 2008 1 200 kg, gasolina 900 kg |
| Conductores | 5 | Con licencia y horario; dos salen desde su casa |
| Pedidos | 20 | Distintas ventanas, prioridades y pesos |
| Usuarios | 5 | Uno por rol más un evaluador |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Modelo lógico, físico y georreferenciado |

[← Índice de documentación](../README.md)
