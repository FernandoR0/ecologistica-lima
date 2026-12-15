"""RF-04 / RES-10 · Trazado por calles (OSRM simulado) y rutas alternas más seguras."""

import io
import json

import pytest

from app.services import trazado

ZONA = {"nombre": "Ciudad Satélite (Santa Anita)", "poligono": [[-12.0, -77.0], [-12.0, -76.98], [-12.02, -76.98],
                                                                 [-12.02, -77.0]]}
A, B, C = (-11.99, -77.01), (-12.03, -76.97), (-11.99, -77.01)


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _osrm(respuestas, pedidas):
    def urlopen(peticion, timeout):
        url = peticion.full_url
        pedidas.append(url)
        for clave, datos in respuestas.items():
            if clave in url:
                return _Resp(json.dumps(datos).encode())
        raise OSError("sin red")
    return urlopen


def _paso(*coords):
    return {"geometry": {"coordinates": [[lng, lat] for lat, lng in coords]}}


@pytest.fixture(autouse=True)
def _sin_cache():
    trazado._pedir.cache_clear()
    yield
    trazado._pedir.cache_clear()


def test_tramo_por_calles_y_alterna_segura(monkeypatch):
    por_zona = _paso(A, (-12.01, -76.99), B)  # cruza la zona de riesgo
    ruta = {"code": "Ok", "routes": [{"legs": [
        {"distance": 6000, "steps": [por_zona]},
        {"distance": 6000, "steps": [_paso(B, (-12.03, -77.02), C)]},
    ]}]}
    alternas = {"code": "Ok", "routes": [
        {"distance": 6000, "geometry": por_zona["geometry"]},
        {"distance": 7000, "geometry": _paso(A, (-11.99, -76.97), B)["geometry"]},  # rodea la zona
        {"distance": 20000, "geometry": _paso(A, (-11.9, -76.9), B)["geometry"]},  # demasiado larga
    ]}
    pedidas = []
    monkeypatch.setattr(trazado.urllib.request, "urlopen",
                        _osrm({"steps=true": ruta, "alternatives=3": alternas}, pedidas))
    res = trazado.trazar([A, B, C], [ZONA])
    assert res["fuente"] == "OSRM"
    primero, segundo = res["tramos"]
    assert primero["estado"] == "ALTERNA_SEGURA" and primero["km"] == 7.0
    assert primero["zonas"] == ["Ciudad Satélite (Santa Anita)"]  # la zona que evita
    assert [-11.99, -76.97] in primero["linea"]
    assert segundo["estado"] == "NORMAL" and segundo["km"] == 6.0
    assert "-77.010000,-11.990000" in pedidas[0]  # OSRM recibe longitud,latitud


def test_sin_alterna_avisa_que_cruza_riesgo(monkeypatch):
    ruta = {"code": "Ok", "routes": [{"legs": [{"distance": 5000, "steps": [_paso(A, (-12.01, -76.99), B)]}]}]}
    monkeypatch.setattr(trazado.urllib.request, "urlopen", _osrm({"steps=true": ruta}, []))
    tramo = trazado.trazar([A, B], [ZONA])["tramos"][0]
    assert tramo["estado"] == "CRUZA_RIESGO" and tramo["zonas"] == ["Ciudad Satélite (Santa Anita)"]


def test_sin_osrm_se_dibuja_en_linea_recta(monkeypatch):
    monkeypatch.setattr(trazado.urllib.request, "urlopen", _osrm({}, []))
    res = trazado.trazar([A, B, C], [ZONA])
    assert res["fuente"] == "LINEA_RECTA"
    assert [t["linea"] for t in res["tramos"]] == [[list(A), list(B)], [list(B), list(C)]]


def test_api_trazado_y_acceso_del_conductor(client, admin, db, monkeypatch):
    from app.models import Conductor, Usuario  # noqa: PLC0415
    from tests.conftest import token  # noqa: PLC0415
    from tests.test_api import _crear_flota, _crear_pedidos, _optimizar  # noqa: PLC0415

    monkeypatch.setattr(trazado.urllib.request, "urlopen", _osrm({}, []))
    _crear_flota(client, admin, n=1)
    _crear_pedidos(client, admin, 2)
    ruta = _optimizar(client, admin)["rutas"][0]
    r = client.get(f"/api/rutas/{ruta['id']}/trazado", headers=admin)
    assert r.status_code == 200
    datos = r.json()
    assert datos["fuente"] == "LINEA_RECTA" and len(datos["tramos"]) == len(ruta["paradas"]) + 1
    assert client.get("/api/rutas/9999/trazado", headers=admin).status_code == 404
    # RES-08: un conductor sin esa ruta no puede ver su trazado; el dueño sí
    h = token(client, "cond@test.pe")
    assert client.get(f"/api/rutas/{ruta['id']}/trazado", headers=h).status_code == 404
    db.query(Conductor).one().usuario_id = db.query(Usuario).filter_by(correo="cond@test.pe").one().id
    db.commit()
    assert client.get(f"/api/rutas/{ruta['id']}/trazado", headers=h).status_code == 200
