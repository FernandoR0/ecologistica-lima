[← Índice de documentación](../README.md)

# Documentación de la API REST (Swagger / OpenAPI)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima API 2.0.0 |
| Especificación | OpenAPI 3.1, archivo [openapi.json](openapi.json) |
| Swagger UI | `http://localhost:8000/docs` (ReDoc en `/redoc`) |
| Versión del documento | 1.0.0 |
| Fecha | 15/12/2026 |

FastAPI genera la especificación desde el código: tipos, validaciones (rangos de Lima, horas, DNI, placas) y ejemplos
salen de `backend/app/schemas.py`. El archivo `openapi.json` de esta carpeta es una copia exportada para revisarla sin
levantar el servidor. Para actualizarlo, con la API encendida se descarga `http://localhost:8000/openapi.json` y se
reemplaza el archivo.

---

## 1. Autenticación

1. `POST /api/auth/login` con `{"correo": "planificador@ecologistica.pe", "password": "Plan123*"}`.
2. La respuesta trae `access_token` (JWT HS256, 8 h) y el usuario con su rol.
3. En Swagger, pulsar **Authorize** y pegar el token. En otros clientes: cabecera `Authorization: Bearer <token>`.

Errores comunes: `401` token ausente o vencido, `403` rol sin permiso, `423` cuenta bloqueada por intentos fallidos.

## 2. Endpoints

| Método | Ruta | Rol | Descripción | RF |
|---|---|---|---|---|
| POST | `/api/auth/login` | Público | Inicia sesión | — |
| GET | `/api/auth/me` | Autenticado | Usuario actual | — |
| GET | `/api/auth/usuarios` | ADMIN, AUDITOR | Lista usuarios | — |
| POST | `/api/auth/usuarios` | ADMIN | Crea un usuario | — |
| PUT | `/api/auth/usuarios/{id}` | ADMIN | Cambia nombre, rol o estado | — |
| GET | `/api/vehiculos`, `/api/vehiculos/{id}` | Autenticado | Flota | RF-01 |
| POST, PUT, DELETE | `/api/vehiculos[/{id}]` | ADMIN, PLANIFICADOR | Crear, editar, desactivar | RF-01 |
| GET | `/api/conductores`, `/api/conductores/{id}` | Autenticado | Conductores | RF-08 |
| POST, PUT, DELETE | `/api/conductores[/{id}]` | ADMIN, PLANIFICADOR | Crear, editar, desactivar | RF-08 |
| GET | `/api/clientes`, `/api/clientes/{id}` | Autenticado | Clientes | RF-09 |
| POST, PUT, DELETE | `/api/clientes[/{id}]` | ADMIN, PLANIFICADOR | Crear, editar, desactivar | RF-09 |
| GET | `/api/pedidos`, `/api/pedidos/{id}` | Autenticado | Pedidos (paginado con `pagina` y `limite`) | RF-02 |
| POST, PUT, DELETE | `/api/pedidos[/{id}]` | ADMIN, PLANIFICADOR | Crear, editar, cancelar (re-optimiza si está en ruta) | RF-02 |
| POST | `/api/rutas/optimizar` | ADMIN, PLANIFICADOR | Genera el plan con Búsqueda Tabú | RF-03 |
| GET | `/api/rutas`, `/api/rutas/{id}` | Autenticado | Rutas (filtros `fecha`, `estado`, `vigentes`) y detalle | RF-04 |
| GET | `/api/rutas/{id}/trazado` | Autenticado (conductor solo la suya) | Trazado por calles (OSRM) con alternas más seguras: `NORMAL`, `ALTERNA_SEGURA`, `CRUZA_RIESGO` o `LINEA_RECTA` por tramo | RF-04, RES-10 |
| PATCH | `/api/rutas/{id}/estado` | ADMIN, PLANIFICADOR | PLANIFICADA → EN_CURSO → COMPLETADA | — |
| POST | `/api/rutas/{id}/reoptimizar` | ADMIN, PLANIFICADOR | Registra un incidente y re-optimiza | RF-07 |
| GET | `/api/rutas/{id}/incidentes` | Autenticado | Historial de incidentes | RF-07 |
| GET | `/api/rutas/mias` | Autenticado (devuelve las del conductor) | Rutas vigentes del conductor | — |
| POST | `/api/rutas/mias/{id}/reporte` | Conductor dueño de la ruta | Reporta un problema y su ruta se re-optimiza | RF-07 |
| PATCH | `/api/rutas/{id}/paradas/{pid}/entregada` | Conductor (solo su ruta), ADMIN, PLANIFICADOR | Marca la entrega | — |
| PUT | `/api/rutas/{id}/paradas/{pid}/evidencia` | Conductor (solo su ruta), ADMIN, PLANIFICADOR | Sube la foto (máx. 400 KB) | — |
| GET | `/api/rutas/{id}/paradas/{pid}/evidencia` | Autenticado (conductor solo la suya) | Foto de la entrega | — |
| GET | `/api/indicadores` | Autenticado | KPI del día o de un rango | RF-05 |
| GET | `/api/indicadores/sostenibilidad` | Autenticado | Créditos de carbono y meta de cero neto | RF-06 |
| GET | `/api/indicadores/reporte.pdf` | Autenticado | Reporte PDF por rango de fechas | RF-06 |
| GET | `/api/indicadores/costo-ciclo-vida` | Autenticado | Costo del ciclo de vida por vehículo | RES-01 |
| GET | `/api/compensacion/plan`, `/api/compensacion` | Autenticado | Plan y compensaciones hechas | RF-10 |
| POST | `/api/compensacion` | ADMIN, PLANIFICADOR | Registra una compensación | RF-10 |
| GET | `/api/configuracion` | ADMIN, PLANIFICADOR, AUDITOR | Parámetros del motor y regla de placa | — |
| PUT | `/api/configuracion` | ADMIN | Cambia los parámetros | — |
| GET | `/api/zonas` | Autenticado | Zonas georreferenciadas (filtro `tipo`) | RES-09 |
| POST, DELETE | `/api/zonas[/{id}]` | ADMIN | Crea o elimina una zona | RES-09 |
| GET | `/api/auditoria`, `/api/auditoria/exportar.csv` | ADMIN, AUDITOR | Bitácora y exportación | — |
| GET, POST | `/api/sus/preguntas`, `/api/sus` | Autenticado | Encuesta SUS | — |
| GET | `/api/sus/resultados` | ADMIN, AUDITOR | Resultados SUS | — |
| GET | `/api/health` | Público | Estado del servicio | — |

Los permisos exactos de cada endpoint están en los `Depends(...)` de `backend/app/api/routers/`; Swagger muestra los
códigos de respuesta de cada uno.

## 3. Ejemplos

### Generar rutas

```http
POST /api/rutas/optimizar
Authorization: Bearer <token>
Content-Type: application/json

{"fecha": "2026-12-15", "limite_segundos": 30}
```

Respuesta `200` (resumida):

```json
{
  "estado": "FACTIBLE",
  "rutas": [{"id": 1, "vehiculo": {"placa": "EXA-305", "combustible": "ELECTRICO"},
             "distancia_km": 23.6, "co2_kg": 0.86, "descanso_min": 60,
             "paradas": [{"orden": 1, "hora_llegada": "08:21", "congestion": "ALTA",
                          "pedido": {"codigo": "PED-0004", "cliente_nombre": "Restaurante El Sabor Norteño"}}]}],
  "no_asignados": [],
  "ahorro_km": 44.3,
  "tiempo_calculo_ms": 5016,
  "fuente_trafico": "PERFIL"
}
```

`409` si no hay vehículos disponibles (por ejemplo, todos con restricción de placa ese día).

### Registrar un incidente (planificador)

```http
POST /api/rutas/3/reoptimizar
{"tipo": "BLOQUEO_VIA", "hora_actual": "10:30", "demora_min": 20, "descripcion": "Feria en Av. Gran Chimú"}
```

Tipos: `TRAFICO`, `ACCIDENTE`, `BLOQUEO_VIA`, `CLIMA`, `INSEGURIDAD`, `AVERIA_VEHICULO`, `PEDIDO_NUEVO` (con `pedido_id`),
`CANCELACION` (con `pedido_id`).

### Reporte del conductor

```http
POST /api/rutas/mias/3/reporte
{"tipo": "INSEGURIDAD", "demora_min": 5}
```

Tipos: `TRAFICO`, `ACCIDENTE`, `BLOQUEO_VIA`, `CLIMA`, `INSEGURIDAD`, `AVERIA_VEHICULO`. La hora la pone el servidor (hora de
Lima). Responde `404` si la ruta no es del conductor.

### Crear una zona

```http
POST /api/zonas
{"nombre": "Jr. Los Cedros (calle de tierra)", "tipo": "NO_PAVIMENTADA",
 "poligono": [[-11.965, -76.995], [-11.965, -76.982], [-11.975, -76.982], [-11.975, -76.995]]}
```

Los vértices fuera del rango de Lima Este se rechazan con `422`.

## 4. Convenciones

| Aspecto | Regla |
|---|---|
| Formato | JSON UTF-8; horas `HH:MM` (24 h, hora de Lima); fechas ISO `AAAA-MM-DD` |
| Coordenadas | Grados decimales WGS84; latitud entre -12.12 y -11.85, longitud entre -77.10 y -76.78 |
| Errores | `{"detail": "mensaje en español"}`; `422` incluye el campo que falló |
| Caché | `ETag` en GET; el cliente puede enviar `If-None-Match` y recibir `304` |
| Compresión | GZip si el cliente lo acepta |
| Fuerza bruta | 3 intentos fallidos bloquean la cuenta 15 minutos (`423`) |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Documentación de la API 2.0.0 para Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
