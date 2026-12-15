"""Tráfico en tiempo real con Google Routes API (RF-03, RF-07). Google se simula: las pruebas no usan internet."""

import json
import urllib.error
from datetime import date, datetime, timedelta

import pytest

from app.core.config import settings
from app.optimization.geo import hora_a_min
from app.optimization.vrptw import Instancia, PedidoNodo, VehiculoRecurso, congestion_por_relacion, resolver
from app.services import trafico
from tests.test_api import _crear_flota, _crear_pedidos, _optimizar

DEPOSITO = (-11.9930, -77.0095)


class _Respuesta:
    def __init__(self, cuerpo: dict):
        self._cuerpo = json.dumps(cuerpo).encode()

    def read(self):
        return self._cuerpo

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def _google_falso(peticiones: list, duracion="1800s", estatica="900s"):
    """Simula Routes API: un tramo por cada par de puntos consecutivos."""

    def urlopen(peticion, timeout):
        cuerpo = json.loads(peticion.data)
        peticiones.append((peticion, cuerpo))
        tramos = len(cuerpo["intermediates"]) + 1
        legs = [{"duration": duracion, "staticDuration": estatica, "distanceMeters": 3000}] * tramos
        return _Respuesta({"routes": [{"legs": legs}]})

    return urlopen


@pytest.fixture
def con_clave(monkeypatch):
    monkeypatch.setattr(settings, "GOOGLE_MAPS_API_KEY", "clave-de-prueba")


def test_colores_por_relacion_con_y_sin_trafico():
    assert congestion_por_relacion(1.0) == "VERDE"
    assert congestion_por_relacion(1.3) == "AMARILLO"
    assert congestion_por_relacion(2.0) == "ROJO"


def test_hora_de_salida_solo_si_es_futura():
    assert trafico._salida(date(2020, 1, 1), 8 * 60) is None
    manana = (datetime.now(trafico.LIMA) + timedelta(days=1)).date()
    assert trafico._salida(manana, 8 * 60).endswith("08:00:00-05:00")


def test_consulta_a_google_con_trafico_y_paradas_intermedias(monkeypatch, con_clave):
    peticiones = []
    monkeypatch.setattr(trafico.urllib.request, "urlopen", _google_falso(peticiones))
    puntos = [DEPOSITO, (-12.0, -77.0), (-12.01, -77.0), DEPOSITO]
    assert trafico.tiempos_ruta(puntos, None) == [(30, 2.0)] * 3
    peticion, cuerpo = peticiones[0]
    assert cuerpo["routingPreference"] == "TRAFFIC_AWARE" and len(cuerpo["intermediates"]) == 2
    assert peticion.get_header("X-goog-api-key") == "clave-de-prueba"
    assert "staticDuration" in peticion.get_header("X-goog-fieldmask")


def test_ruta_larga_se_parte_en_varias_consultas(monkeypatch, con_clave):
    peticiones = []
    monkeypatch.setattr(trafico.urllib.request, "urlopen", _google_falso(peticiones))
    puntos = [(-12.0 - i * 0.001, -77.0) for i in range(31)]  # 30 tramos
    assert len(trafico.tiempos_ruta(puntos, None)) == 30
    assert len(peticiones) == 2


def test_sin_respuesta_de_google_se_usa_el_perfil(monkeypatch, con_clave):
    def caido(*_a, **_k):
        raise urllib.error.URLError("sin conexión")

    monkeypatch.setattr(trafico.urllib.request, "urlopen", caido)
    assert trafico.tiempos_ruta([DEPOSITO, (-12.0, -77.0)], None) is None


def test_sin_clave_no_se_consulta(monkeypatch):
    monkeypatch.setattr(settings, "GOOGLE_MAPS_API_KEY", "")
    assert trafico.consultor(date(2026, 12, 15)) is None


def _instancia():
    pedidos = [PedidoNodo(i, -12.0 - i * 0.005, -77.0, 50, hora_a_min("08:00"), hora_a_min("18:00")) for i in (1, 2)]
    return Instancia(deposito=DEPOSITO, pedidos=pedidos, vehiculos=[VehiculoRecurso(1, 1000, 0.3)])


def test_motor_usa_el_tiempo_real_de_cada_tramo():
    def trafico_alto(rutas):
        return [[(45, 2.0)] * (len(puntos) - 1) for puntos, _ in rutas]

    plan = resolver(_instancia(), 1, trafico_alto)
    assert plan.fuente_trafico == "GOOGLE"
    paradas = plan.rutas[0].paradas
    assert all(p.tiempo_tramo_min == 45 and p.congestion == "ROJO" for p in paradas)
    assert paradas[1].llegada_min - paradas[0].llegada_min == 10 + 45  # servicio + tramo con tráfico


def test_motor_sin_dato_de_trafico_usa_el_perfil():
    plan = resolver(_instancia(), 1, lambda rutas: [None for _ in rutas])
    assert plan.fuente_trafico == "PERFIL"
    assert all(p.tiempo_tramo_min < 45 for p in plan.rutas[0].paradas)


def test_api_planifica_con_trafico_real(client, admin, monkeypatch, con_clave):
    peticiones = []
    monkeypatch.setattr(trafico.urllib.request, "urlopen", _google_falso(peticiones))
    _crear_flota(client, admin, 1)
    _crear_pedidos(client, admin, 3)
    plan = _optimizar(client, admin)
    assert plan["fuente_trafico"] == "GOOGLE" and peticiones
    assert all(p["congestion"] == "ROJO" and p["tiempo_tramo_min"] == 30 for p in plan["rutas"][0]["paradas"])


def test_api_sin_clave_informa_perfil(client, admin, monkeypatch):
    monkeypatch.setattr(settings, "GOOGLE_MAPS_API_KEY", "")
    _crear_flota(client, admin, 1)
    _crear_pedidos(client, admin, 2)
    assert _optimizar(client, admin)["fuente_trafico"] == "PERFIL"
