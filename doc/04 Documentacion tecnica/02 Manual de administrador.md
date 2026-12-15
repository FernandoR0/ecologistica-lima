[← Índice de documentación](../README.md)

# Manual de administrador

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión | 1.0.0 |
| Fecha | 15/12/2026 |
| Autor | Fernando Rodrigo Chaupis Espinoza |

---

## 1. Instalación

Requisitos: Python 3.12, Node.js 22 y, opcionalmente, Docker Desktop.

**Con Docker (recomendado):**

```bash
cp .env.example .env              # cambiar JWT_SECRET
docker compose up --build         # PostgreSQL + API (8000, carga los datos de Lima) + frontend (5173)
```

**Sin Docker:**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Linux / Mac: source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed                # crea tablas y datos de demostración (SQLite si no hay DATABASE_URL)
python -m app.seed --reiniciar    # borra todos los datos y recarga la demostración (solo para ensayos)
uvicorn app.main:app --reload     # http://localhost:8000/docs

cd ../frontend
npm ci
npm run dev                       # http://localhost:5173
```

## 2. Variables de entorno

| Variable | Ejemplo | Descripción |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg://eco:eco@db:5432/ecologistica` | Conexión a la base |
| `JWT_SECRET` | valor largo y aleatorio | Firma de los tokens; **cambiar siempre** |
| `JWT_EXPIRE_MINUTES` | 480 | Duración de la sesión (una jornada) |
| `CORS_ORIGINS` | `http://localhost:5173` | Orígenes permitidos para el frontend |
| `DEPOT_LAT`, `DEPOT_LNG` | -11.9930, -77.0095 | Depósito de DistriRápido en SJL |
| `SOLVER_TIME_LIMIT_S` | 30 | Límite del motor si no hay configuración guardada |
| `GOOGLE_MAPS_API_KEY` | clave de Google Cloud | Tráfico en tiempo real (Routes API). Vacía = perfil de hora punta. Va solo en `.env`, nunca en el repositorio |
| `VITE_API_URL` | `http://localhost:8000/api` | URL de la API para el frontend |

### Activar el tráfico en tiempo real (Google Maps Routes API)

En la versión entregada esta función está implementada pero **no activada**: Google exige completar un perfil de
facturación con tarjeta y un prepago antes de habilitar Routes API. Sin clave, el sistema usa el perfil de hora punta.
Para activarla:

1. En [Google Cloud Console](https://console.cloud.google.com/) crear un proyecto y completar su perfil de
   facturación.
2. En *APIs y servicios → Biblioteca*, habilitar **Routes API**.
3. En *APIs y servicios → Credenciales*, crear una clave de API y, en *Restricciones de API*, dejarla limitada a
   Routes API.
4. En *APIs y servicios → Routes API → Cuotas*, bajar el límite de solicitudes por día (por ejemplo, 200). Al llegar al
   límite Google rechaza las consultas en lugar de cobrarlas, y el sistema sigue funcionando con el perfil de hora
   punta.
5. Copiar la clave en `GOOGLE_MAPS_API_KEY` del archivo `.env` y reiniciar la API.

Cada plan consulta a Google una vez por ruta generada (por ejemplo, 3 rutas = 3 consultas). La pantalla *Rutas* indica
si los tiempos vienen de Google ("tráfico en tiempo real") o del perfil de hora punta.

## 3. Usuarios y roles

En **Administración → Usuarios** se crean cuentas con rol ADMIN, PLANIFICADOR, CONDUCTOR o AUDITOR, y se activan o
desactivan (el ADMIN no puede desactivarse a sí mismo). La contraseña inicial debe tener al menos 8 caracteres. Para que
un conductor vea su ruta, su ficha en **Conductores** debe estar enlazada a su usuario.

Usuarios de demostración que crea el seed:

| Rol | Correo | Contraseña |
|---|---|---|
| ADMIN | admin@ecologistica.pe | Admin123* |
| PLANIFICADOR | planificador@ecologistica.pe | Plan123* |
| CONDUCTOR | conductor@ecologistica.pe | Cond123* |
| AUDITOR | auditor@ecologistica.pe | Audi123* |

En producción se deben cambiar o desactivar.

## 4. Parámetros del motor

**Administración → Parámetros del motor** (se aplican al siguiente plan):

| Parámetro | Valor inicial | Efecto |
|---|--:|---|
| Velocidad urbana promedio | 25 km/h | Tiempo de los tramos fuera de hora punta |
| Velocidad en hora punta (7-9 y 17-20) | 15 km/h | Tiempo de los tramos en hora punta |
| Factor vial | 1,3 | Distancia por calles ÷ distancia en línea recta |
| Peso del CO₂ | 1,0 | Cuánto pesan las emisiones frente a la distancia (0 = solo distancia) |
| Minutos de descarga | 10 | Tiempo de servicio en cada parada |
| Tiempo máximo del motor | 30 s | Límite de la Búsqueda Tabú (meta ≤ 45 s) |
| Precio del diésel | S/ 17,50 por galón | Ahorro en soles y costo del ciclo de vida |
| Costo de mantenimiento | S/ 1,20 por km | Costo del ciclo de vida |

### Regla de placa por día

Campo **Regla de placa por día**. Formato `día:dígitos;día:dígitos`, con el día de 1 (lunes) a 7 (domingo) y los
últimos dígitos de placa que no pueden circular. El seed carga:

```
1:1,2;2:3,4;3:5,6;4:7,8;5:9,0
```

(lunes 1 y 2, martes 3 y 4, miércoles 5 y 6, jueves 7 y 8, viernes 9 y 0). Vacío = sin restricción. Si la
Municipalidad de Lima o el MTC cambian la regla, solo se edita este campo.

## 5. Zonas del mapa

**Administración → Zonas del mapa** es la carga manual de datos de RES-09:

1. Toca el mapa para marcar las esquinas de la zona (al menos 3). **Deshacer punto** quita la última.
2. Escribe el nombre (por ejemplo, "Jr. Los Cedros, calle de tierra") y elige el tipo.
3. Pulsa **Guardar zona**. Se aplica desde el siguiente plan o re-optimización.

| Tipo | Efecto en el motor | Ejemplos en Lima Este |
|---|---|---|
| Acceso restringido | Diésel de más de 15 años no puede atender pedidos ahí | Centro Histórico |
| Zona de riesgo | Tramos 1,5 veces más caros: se evitan si hay alternativa | Ciudad Satélite (Santa Anita), cerros de SJL, puntos con accidentes según la PNP |
| Zona sensible | Tramos 1,2 veces más caros | Colegios, hospitales, parques zonales |
| Vía sin pavimentar | Solo vehículos de hasta 1 000 kg | Laderas de SJL (Jicamarca, Mariscal Cáceres) |
| Neblina | De junio a setiembre: tramos 1,3 veces más caros y 25 % más lentos de 6:00 a 8:00 | Zonas altas de SJL |

Para retirar una zona usa **Eliminar**. Los límites distritales no se pueden borrar desde aquí.

## 6. Bitácora y encuesta

- **Bitácora de auditoría:** inicios de sesión (incluidos los fallidos) y cada operación que cambia datos, con usuario,
  fecha, recurso y resultado. **Exportar CSV** está disponible también para el AUDITOR.
- **Resultados de la encuesta SUS:** puntaje por participante y promedio.

## 7. Respaldo y mantenimiento

| Tarea | Cómo |
|---|---|
| Respaldo diario de PostgreSQL | `pg_dump -Fc ecologistica > respaldo_AAAAMMDD.dump` |
| Restaurar | `pg_restore -d ecologistica respaldo_AAAAMMDD.dump` |
| Salud de la API | `GET /api/health` debe responder `{"status": "ok"}` |
| Pruebas antes de actualizar | `pytest` en backend y `npm test` en frontend |
| Datos personales (Ley N.º 29733) | No registrar datos médicos de conductores; dar de baja usuarios que ya no trabajan |

## 8. Problemas comunes

| Síntoma | Causa probable | Solución |
|---|---|---|
| "Cuenta bloqueada" | 3 intentos fallidos | Esperar 15 minutos |
| Ningún vehículo en el plan | Todos tienen restricción de placa ese día o están en reparto | Revisar la regla de placa o asignar otro vehículo |
| Muchos pedidos "sin asignar" en SJL alto | Están en vía sin pavimentar y no hay vehículos livianos | Asignar un vehículo de hasta 1 000 kg o una moto |
| El plan tarda más de 45 s | Límite del motor mayor a 45 | Bajar "Tiempo máximo del motor" |
| El buscador de direcciones no encuentra el lugar | Dirección informal o fuera de la zona de reparto | Marcar el punto tocando el mapa |
| Rutas dice "perfil de hora punta" teniendo clave | Clave mal copiada, Routes API sin habilitar, cupo diario agotado o sin internet | Revisar la clave y la API en Google Cloud Console; el aviso exacto queda en el log de la API |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Manual de administrador para la versión de Lima |

[← Índice de documentación](../README.md)
