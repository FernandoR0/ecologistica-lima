"""Tráfico en tiempo real con Google Maps Routes API (RF-03, RF-07, RES-09).

Después de optimizar, cada ruta se consulta a Google con sus paradas como puntos intermedios y la preferencia
`TRAFFIC_AWARE`. Google devuelve por tramo la duración con el tráfico actual (`duration`) y sin tráfico
(`staticDuration`). Con esa duración el motor recalcula llegadas, ventanas de tiempo y el color de congestión de
cada tramo, incluidos los corredores más cargados de Lima Este (Av. Próceres, Av. Fernando Belaúnde, Panamericana
Norte) cuando la ruta pasa por ellos.

Si no hay clave (`GOOGLE_MAPS_API_KEY`), si Google no responde o si se superó el cupo diario configurado en la
consola de Google, el tramo queda sin dato y el motor usa el perfil de hora punta (respaldo, RES-09).
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

from app.core.config import settings

URL_ROUTES = "https://routes.googleapis.com/directions/v2:computeRoutes"
CAMPOS = "routes.legs.duration,routes.legs.staticDuration,routes.legs.distanceMeters"
MAX_INTERMEDIOS = 25  # límite de Routes API por consulta
LIMA = timezone(timedelta(hours=-5))
log = logging.getLogger(__name__)

Punto = tuple[float, float]
Tramo = tuple[int, float]  # (minutos con tráfico, duración con tráfico / duración sin tráfico)


def activo() -> bool:
    return bool(settings.GOOGLE_MAPS_API_KEY)


def _ubicacion(p: Punto) -> dict:
    return {"location": {"latLng": {"latitude": p[0], "longitude": p[1]}}}


def _segundos(valor: str | None) -> int | None:
    """Routes API entrega las duraciones como texto: '754s'."""
    if not valor:
        return None
    return int(float(valor.rstrip("s")))


def _salida(fecha: date, minuto: int) -> str | None:
    """Hora de salida en RFC 3339. Si ya pasó, se omite y Google usa el tráfico de este momento."""
    salida = datetime(fecha.year, fecha.month, fecha.day, tzinfo=LIMA) + timedelta(minutes=minuto)
    if salida <= datetime.now(LIMA) + timedelta(minutes=1):
        return None
    return salida.isoformat()


def _consultar(puntos: list[Punto], salida: str | None) -> list[Tramo | None]:
    """Una consulta a Routes API; devuelve por tramo (minutos con tráfico, duración con tráfico / sin tráfico)."""
    cuerpo = {
        "origin": _ubicacion(puntos[0]),
        "destination": _ubicacion(puntos[-1]),
        "intermediates": [_ubicacion(p) for p in puntos[1:-1]],
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE",
        "languageCode": "es-419",
        "units": "METRIC",
    }
    if salida:
        cuerpo["departureTime"] = salida
    peticion = urllib.request.Request(  # noqa: S310 - URL fija de Google
        URL_ROUTES, data=json.dumps(cuerpo).encode(), method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": settings.GOOGLE_MAPS_API_KEY,
            "X-Goog-FieldMask": CAMPOS,
        },
    )
    with urllib.request.urlopen(peticion, timeout=settings.TRAFICO_TIMEOUT_S) as resp:  # noqa: S310
        datos = json.loads(resp.read().decode())
    tramos = datos["routes"][0]["legs"]
    resultado: list[Tramo | None] = []
    for t in tramos:
        con_trafico, sin_trafico = _segundos(t.get("duration")), _segundos(t.get("staticDuration"))
        if con_trafico is None:
            resultado.append(None)
            continue
        relacion = con_trafico / sin_trafico if sin_trafico else 1.0
        resultado.append((max(1, round(con_trafico / 60)), round(relacion, 3)))
    return resultado


def tiempos_ruta(puntos: list[Punto], salida: str | None) -> list[Tramo | None] | None:
    """Datos de tráfico de cada tramo de la ruta, o None si no hay dato."""
    tramos = len(puntos) - 1
    try:
        minutos: list[Tramo | None] = []
        # Rutas largas: se parten en bloques que comparten el punto de corte
        paso = MAX_INTERMEDIOS + 1
        for i in range(0, tramos, paso):
            minutos += _consultar(puntos[i:i + paso + 1], salida if i == 0 else None)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError) as e:
        log.warning("Tráfico en tiempo real no disponible, se usa el perfil de hora punta: %s", e)
        return None
    return minutos if len(minutos) == tramos else None


def consultor(fecha: date):
    """Función que el motor llama con todas las rutas a la vez (consultas en paralelo)."""
    if not activo():
        return None

    def tiempos(rutas: list[tuple[list[Punto], int]]) -> list[list[Tramo | None] | None]:
        with ThreadPoolExecutor(max_workers=8) as ejecutor:
            return list(ejecutor.map(lambda r: tiempos_ruta(r[0], _salida(fecha, r[1])), rutas))

    return tiempos
