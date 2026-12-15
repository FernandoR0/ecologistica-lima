"""RF-04 / RES-10 · Trazado de las rutas por las calles de Lima y rutas alternas más seguras.

El motor (`vrptw.py`) decide el orden de las paradas. Para dibujar la ruta en el mapa por las calles reales, cada
ruta se consulta a OSRM (Open Source Routing Machine, con datos de OpenStreetMap, código abierto como pide RES-06)
con todas sus paradas en orden. OSRM devuelve la geometría de cada tramo.

Rutas alternas más seguras: si el tramo por calles atraviesa una zona de riesgo (por ejemplo, Ciudad Satélite de
Santa Anita o los cerros de SJL), se piden a OSRM hasta tres alternativas para ese tramo y se elige la que pasa
menos por zonas de riesgo, siempre que no alargue el tramo en más de 50 % (el mismo multiplicador de riesgo del
motor). El tramo queda marcado como `ALTERNA_SEGURA`; si no hay alternativa, como `CRUZA_RIESGO` para avisar.

Si OSRM no responde (sin señal, servicio caído), el tramo se dibuja en línea recta (`LINEA_RECTA`) y la
aplicación sigue funcionando (RNF-06).
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from app.core.config import settings
from app.optimization.geo import punto_en_poligono

log = logging.getLogger(__name__)

Punto = tuple[float, float]
MAX_ALARGUE = 1.5  # una alterna segura se acepta si no alarga el tramo más de 50 %


def _url(puntos: tuple[Punto, ...], extra: str) -> str:
    # OSRM recibe longitud,latitud
    coords = ";".join(f"{lng:.6f},{lat:.6f}" for lat, lng in puntos)
    return f"{settings.OSRM_URL.rstrip('/')}/route/v1/driving/{coords}?{extra}"


@lru_cache(maxsize=512)
def _pedir(url: str) -> dict | None:
    peticion = urllib.request.Request(url, headers={"User-Agent": "EcoLogistica-Lima/1.0"})  # noqa: S310
    try:
        with urllib.request.urlopen(peticion, timeout=settings.OSRM_TIMEOUT_S) as resp:  # noqa: S310
            datos = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        log.warning("OSRM no respondió: %s", e)
        return None
    return datos if datos.get("code") == "Ok" else None


def _a_latlng(coordenadas: list[list[float]]) -> list[list[float]]:
    return [[round(lat, 6), round(lng, 6)] for lng, lat in coordenadas]


def puntos_en_riesgo(linea: list[list[float]], zonas: list[dict]) -> list[str]:
    """Nombres de las zonas de riesgo que atraviesa la línea (lista de [lat, lng])."""
    return [z["nombre"] for z in zonas if any(punto_en_poligono(p[0], p[1], z["poligono"]) for p in linea)]


def _fraccion_en_riesgo(linea: list[list[float]], zonas: list[dict]) -> float:
    if not linea or not zonas:
        return 0.0
    dentro = sum(1 for p in linea if any(punto_en_poligono(p[0], p[1], z["poligono"]) for z in zonas))
    return dentro / len(linea)


def _alterna_segura(a: Punto, b: Punto, metros: float, zonas: list[dict]) -> dict | None:
    """Pide alternativas para el tramo a→b y devuelve la que menos pasa por zonas de riesgo, o None."""
    datos = _pedir(_url((a, b), "overview=full&geometries=geojson&alternatives=3"))
    if not datos:
        return None
    mejor = None
    for ruta in datos.get("routes", []):
        linea = _a_latlng(ruta["geometry"]["coordinates"])
        if ruta["distance"] > metros * MAX_ALARGUE:
            continue
        riesgo = _fraccion_en_riesgo(linea, zonas)
        if mejor is None or riesgo < mejor[0]:
            mejor = (riesgo, linea, ruta["distance"])
    return {"linea": mejor[1], "metros": mejor[2], "riesgo": mejor[0]} if mejor else None


def trazar(puntos: list[Punto], zonas_riesgo: list[dict]) -> dict:
    """Geometría por calles de una ruta (partida, paradas en orden y depósito).

    Devuelve {"fuente": "OSRM" | "LINEA_RECTA", "tramos": [{"linea", "km", "estado", "zonas"}]} con un tramo por
    cada par de puntos consecutivos.
    """
    rectos = [
        {"linea": [list(a), list(b)], "km": None, "estado": "LINEA_RECTA", "zonas": []}
        for a, b in zip(puntos, puntos[1:], strict=False)
    ]
    if len(puntos) < 2 or not settings.OSRM_URL:
        return {"fuente": "LINEA_RECTA", "tramos": rectos}
    datos = _pedir(_url(tuple(puntos), "overview=false&steps=true&geometries=geojson"))
    if not datos or not datos.get("routes"):
        return {"fuente": "LINEA_RECTA", "tramos": rectos}

    tramos = []
    for leg in datos["routes"][0]["legs"]:
        linea: list[list[float]] = []
        for paso in leg.get("steps", []):
            for p in _a_latlng(paso["geometry"]["coordinates"]):
                if not linea or linea[-1] != p:
                    linea.append(p)
        tramos.append({"linea": linea, "km": round(leg["distance"] / 1000, 3), "estado": "NORMAL", "zonas": []})
    if len(tramos) != len(rectos):
        return {"fuente": "LINEA_RECTA", "tramos": rectos}

    # Tramos que pasan por zonas de riesgo: se busca una alterna más segura en paralelo (RES-10)
    con_riesgo = [(k, t) for k, t in enumerate(tramos) if puntos_en_riesgo(t["linea"], zonas_riesgo)]
    if con_riesgo:
        with ThreadPoolExecutor(max_workers=min(4, len(con_riesgo))) as hilos:
            alternas = list(hilos.map(
                lambda kt: _alterna_segura(puntos[kt[0]], puntos[kt[0] + 1], kt[1]["km"] * 1000, zonas_riesgo),
                con_riesgo,
            ))
        for (_, tramo), alterna in zip(con_riesgo, alternas, strict=True):
            # ALTERNA_SEGURA: zonas que se evitan · CRUZA_RIESGO: zonas por las que pasa sin alternativa
            tramo["zonas"] = puntos_en_riesgo(tramo["linea"], zonas_riesgo)
            original = _fraccion_en_riesgo(tramo["linea"], zonas_riesgo)
            if alterna and alterna["riesgo"] < original:
                tramo.update(linea=alterna["linea"], km=round(alterna["metros"] / 1000, 3), estado="ALTERNA_SEGURA")
            else:
                tramo["estado"] = "CRUZA_RIESGO"
    return {"fuente": "OSRM", "tramos": tramos}
