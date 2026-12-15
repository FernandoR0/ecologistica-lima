"""Crea las tablas y carga datos de demostración de Lima Este. Uso: python -m app.seed

Área de reparto: San Juan de Lurigancho (sede), El Agustino, Santa Anita y Ate.
Los límites distritales provienen de OpenStreetMap (© colaboradores de OpenStreetMap, licencia ODbL), simplificados.
Las demás zonas (riesgo, sensibles, vías sin pavimentar y neblina) son polígonos de demostración aproximados; la
empresa registra las suyas desde Administración con datos de la PNP, la municipalidad o los reportes de sus conductores.
"""

import json
import random
from pathlib import Path

from sqlalchemy import select

from app.core.security import hash_password
from app.db import Base, SessionLocal, engine
from app.models import Cliente, Conductor, Configuracion, Pedido, Usuario, Vehiculo, Zona
from app.services.planificacion import PICO_Y_PLACA_LIMA, obtener_configuracion

DATOS = Path(__file__).parent / "data"

# Centros aproximados de las zonas urbanas de cada distrito
DISTRITOS = {
    "San Juan de Lurigancho": (-11.9850, -77.0050),
    "El Agustino": (-12.0430, -76.9980),
    "Santa Anita": (-12.0450, -76.9680),
    "Ate": (-12.0300, -76.9300),
}


def _rect(lat1: float, lng1: float, lat2: float, lng2: float) -> list[list[float]]:
    return [[lat1, lng1], [lat1, lng2], [lat2, lng2], [lat2, lng1]]


CENTRO_HISTORICO = _rect(-12.0400, -77.0400, -12.0550, -77.0200)
ZONAS = [
    # nombre, tipo, polígono
    ("Centro Histórico de Lima (diésel de más de 15 años restringido)", "RESTRINGIDA", CENTRO_HISTORICO),
    ("Ciudad Satélite de Santa Anita (alta incidencia de robos, referencial)", "RIESGO",
     _rect(-12.0480, -76.9780, -12.0560, -76.9660)),
    ("Cerros de San Juan de Lurigancho (alta incidencia de robos, referencial)", "RIESGO",
     _rect(-11.9500, -76.9850, -11.9620, -76.9700)),
    ("Zona escolar y hospitalaria (horario restringido, demostración)", "SENSIBLE",
     _rect(-12.0050, -77.0120, -12.0110, -77.0040)),
    ("Laderas de San Juan de Lurigancho (vías sin pavimentar)", "NO_PAVIMENTADA",
     _rect(-11.9650, -76.9950, -11.9750, -76.9820)),
    ("Zona alta de San Juan de Lurigancho (neblina de junio a setiembre, 6:00-8:00)", "NEBLINA",
     _rect(-11.9450, -76.9950, -11.9650, -76.9650)),
]

CLIENTES = [
    # nombre, distrito, horario, días, punto de referencia, restricción, coordenada fija (opcional)
    ("Bodega El Ahorro", "San Juan de Lurigancho", ("06:00", "21:00"), "LU,MA,MI,JU,VI,SA,DO",
     "Frente al paradero de la Av. Próceres", None, None),
    ("Minimarket Los Jardines", "San Juan de Lurigancho", ("07:00", "21:00"), "LU,MA,MI,JU,VI,SA", None, None, None),
    ("Bodega Los Cerros", "San Juan de Lurigancho", ("06:00", "20:00"), "LU,MA,MI,JU,VI,SA,DO",
     "Altura de la cuadra 20, Mz. C, Lote 5", "Calle de tierra: solo camioneta liviana", (-11.9700, -76.9890)),
    ("Restaurante El Sabor Norteño", "El Agustino", ("08:00", "11:00"), "LU,MA,MI,JU,VI,SA",
     "Frente al mercado Santa Isabel", "No ingresar por la avenida; descargar por el jirón lateral", None),
    ("Farmacia Salud Total", "El Agustino", ("08:00", "12:00"), "LU,MA,MI,JU,VI", None, None, None),
    ("Panadería La Espiga", "Santa Anita", ("05:30", "10:00"), "LU,MA,MI,JU,VI,SA,DO", None,
     "Calle angosta: solo camioneta", None),
    ("Bodega Doña Rosa", "Santa Anita", ("06:00", "21:00"), "LU,MA,MI,JU,VI,SA,DO",
     "Al costado del parque de la Ciudad Satélite", None, (-12.0520, -76.9720)),
    ("Market Ceres", "Ate", ("08:00", "20:00"), "LU,MA,MI,JU,VI,SA", "Frente al óvalo de Ceres", None, None),
    ("Pollería El Vitarteño", "Ate", ("10:00", "16:00"), "LU,MA,MI,JU,VI,SA,DO", None, None, None),
    ("Botica Santa Clara", "Ate", ("08:00", "18:00"), "LU,MA,MI,JU,VI,SA", "Al costado de la comisaría", None, None),
]


def run(reiniciar: bool = False) -> None:
    """Crea las tablas y carga los datos de demostración. Con `reiniciar` borra todo antes (ensayos de la demo)."""
    if reiniciar:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        if db.scalar(select(Usuario).where(Usuario.correo == "admin@ecologistica.pe")):
            print("Datos demo ya cargados.")
            return
        db.add_all([
            Usuario(correo="admin@ecologistica.pe", nombre="Administrador", rol="ADMIN",
                    password_hash=hash_password("Admin123*")),
            Usuario(correo="planificador@ecologistica.pe", nombre="Planificador", rol="PLANIFICADOR",
                    password_hash=hash_password("Plan123*")),
            Usuario(correo="auditor@ecologistica.pe", nombre="Auditor ambiental", rol="AUDITOR",
                    password_hash=hash_password("Audi123*")),
            Usuario(correo="evaluador@ecologistica.pe", nombre="Evaluador de usabilidad", rol="PLANIFICADOR",
                    password_hash=hash_password("Eval123*")),
        ])
        conductor_user = Usuario(correo="conductor@ecologistica.pe", nombre="Luis Quispe", rol="CONDUCTOR",
                                 password_hash=hash_password("Cond123*"))
        db.add(conductor_user)
        # Placas con últimos dígitos distintos: el pico y placa saca a lo más un vehículo por día laborable
        vehs = [
            Vehiculo(placa="BXA-101", tipo="CAMIONETA", capacidad_kg=1500, volumen_m3=8, combustible="DIESEL",
                     rendimiento=9, anio_fabricacion=2018, valor_adquisicion_soles=120000, seguro_anual_soles=3500),
            Vehiculo(placa="BXA-204", tipo="FURGON", capacidad_kg=1000, volumen_m3=10, combustible="GNV",
                     rendimiento=7.5, anio_fabricacion=2016, valor_adquisicion_soles=95000, seguro_anual_soles=3000),
            Vehiculo(placa="EXA-305", tipo="CAMIONETA", capacidad_kg=600, volumen_m3=4, combustible="ELECTRICO",
                     rendimiento=5.5, anio_fabricacion=2023, valor_adquisicion_soles=150000, seguro_anual_soles=4000),
            Vehiculo(placa="DXA-407", tipo="CAMIONETA", capacidad_kg=1200, volumen_m3=6, combustible="DIESEL",
                     rendimiento=8, anio_fabricacion=2008, valor_adquisicion_soles=45000, seguro_anual_soles=2500),
            Vehiculo(placa="BXA-510", tipo="CAMIONETA", capacidad_kg=900, volumen_m3=5, combustible="GASOLINA",
                     rendimiento=10, anio_fabricacion=2020, valor_adquisicion_soles=85000, seguro_anual_soles=2800),
        ]
        db.add_all(vehs)
        db.flush()
        db.add_all([
            Conductor(nombre="Luis Quispe", dni="70000001", licencia="Q70000001", categoria_licencia="A-IIb",
                      anios_experiencia=8, telefono="964000001", disponible_desde="07:00", disponible_hasta="17:00",
                      vehiculo_id=vehs[0].id, usuario_id=conductor_user.id),
            Conductor(nombre="María Huamán", dni="70000002", licencia="Q70000002", categoria_licencia="A-IIb",
                      anios_experiencia=5, telefono="964000002", disponible_desde="07:00", disponible_hasta="16:00",
                      vehiculo_id=vehs[1].id),
            Conductor(nombre="Jorge Rojas", dni="70000003", licencia="Q70000003", categoria_licencia="A-IIa",
                      anios_experiencia=3, telefono="964000003", disponible_desde="08:00", disponible_hasta="17:00",
                      vehiculo_id=vehs[2].id, partida_lat=-12.0420, partida_lng=-76.9600),  # vive en Santa Anita
            Conductor(nombre="Rosa Pari", dni="70000004", licencia="Q70000004", categoria_licencia="A-I",
                      anios_experiencia=12, telefono="964000004", disponible_desde="07:00", disponible_hasta="15:00",
                      vehiculo_id=vehs[3].id),
            Conductor(nombre="Carlos Mendoza", dni="70000005", licencia="Q70000005", categoria_licencia="A-IIa",
                      anios_experiencia=6, telefono="964000005", disponible_desde="07:00", disponible_hasta="16:00",
                      vehiculo_id=vehs[4].id, partida_lat=-12.0300, partida_lng=-76.9250),  # vive en Ate
        ])
        rnd = random.Random(42)  # noqa: S311 - datos de demostración, no criptografía
        clientes = []
        for i, (nombre, distrito, (desde, hasta), dias, referencia, restriccion, fija) in enumerate(CLIENTES):
            if fija:
                lat, lng = fija
            else:
                lat, lng = DISTRITOS[distrito]
                lat, lng = lat + rnd.uniform(-0.008, 0.008), lng + rnd.uniform(-0.008, 0.008)
            clientes.append(Cliente(
                nombre=nombre, telefono=f"96410{i:04d}", direccion=f"Jr. Demostración {100 + i}", distrito=distrito,
                punto_referencia=referencia, restricciones_acceso=restriccion, hora_desde=desde, hora_hasta=hasta,
                dias_atencion=dias, lat=round(lat, 6), lng=round(lng, 6),
            ))
        db.add_all(clientes)
        db.flush()
        for i in range(20):
            cli = clientes[i % len(clientes)]
            ini = rnd.choice(["08:00", "09:00", "10:00", "13:00"])
            fin = {"08:00": "12:00", "09:00": "13:00", "10:00": "16:00", "13:00": "18:00"}[ini]
            db.add(Pedido(
                codigo=f"PED-{i + 1:04d}", cliente_id=cli.id, direccion=cli.direccion,
                punto_referencia=cli.punto_referencia,
                lat=round(cli.lat + rnd.uniform(-0.0008, 0.0008), 6),
                lng=round(cli.lng + rnd.uniform(-0.0008, 0.0008), 6),
                peso_kg=rnd.choice([40, 60, 80, 120, 150, 200]), volumen_m3=rnd.choice([0.2, 0.4, 0.6, 0.8, 1.0]),
                ventana_inicio=ini, ventana_fin=fin,
                prioridad=rnd.choice(["EXPRESS", "ESTANDAR", "ESTANDAR", "ECONOMICO"]),
                tipo_producto=rnd.choice(["PERECEDERO", "NO_PERECEDERO", "NO_PERECEDERO"]),
            ))
        distritos = json.loads((DATOS / "distritos.json").read_text(encoding="utf-8"))
        db.add_all([Zona(nombre=f"Distrito de {n}", tipo="DISTRITO", poligono=p) for n, p in distritos.items()])
        db.add_all([Zona(nombre=n, tipo=t, poligono=p) for n, t, p in ZONAS])
        db.flush()
        conf: Configuracion = obtener_configuracion(db)
        conf.digitos_placa_restringidos = PICO_Y_PLACA_LIMA
        db.commit()
        print("Datos demo cargados. Usuario: admin@ecologistica.pe / Admin123*")
    finally:
        db.close()


if __name__ == "__main__":
    import sys

    run(reiniciar="--reiniciar" in sys.argv)
