"""Prueba de rendimiento del motor de rutas (RNF-01): 150 pedidos y 15 vehículos en Lima Este.

Uso (desde backend/):  python -m scripts.prueba_carga [segundos_limite] [repeticiones]

Mide dos escenarios con las zonas del seed (riesgo, sensibles, vías sin pavimentar y neblina de invierno):
1. Planificación completa: 150 pedidos y 15 vehículos (meta ≤ 45 s).
2. Re-optimización tras una avería: quedan 100 pedidos y 14 vehículos, con el límite de 10 s que usa la API
   (meta < 30 s).
Imprime el tiempo de cada corrida, el P95 y cuántos pedidos quedaron sin asignar.
"""

import json
import random
import statistics
import sys
import time

from app.optimization.geo import hora_a_min
from app.optimization.vrptw import Instancia, PedidoNodo, VehiculoRecurso, resolver
from app.seed import DISTRITOS, ZONAS

DEPOSITO = (-11.9930, -77.0095)  # San Juan de Lurigancho
LIMITE_REOPTIMIZACION_S = 10  # el mismo que usa planificacion.reoptimizar


def _zonas(tipo: str) -> list:
    return [p for _, t, p in ZONAS if t == tipo]


def instancia(semilla: int, n_pedidos: int = 150, n_vehiculos: int = 15) -> Instancia:
    rnd = random.Random(semilla)  # noqa: S311 - datos de prueba
    ventanas = [("08:00", "12:00"), ("09:00", "13:00"), ("10:00", "16:00"), ("13:00", "18:00"), ("08:00", "18:00")]
    centros = list(DISTRITOS.values())
    pedidos = []
    for i in range(n_pedidos):
        ini, fin = rnd.choice(ventanas)
        lat, lng = rnd.choice(centros)
        pedidos.append(PedidoNodo(
            id=i + 1, lat=lat + rnd.uniform(-0.02, 0.02), lng=lng + rnd.uniform(-0.02, 0.02),
            peso_kg=rnd.choice([20, 40, 60, 80, 120]), ventana_inicio=hora_a_min(ini), ventana_fin=hora_a_min(fin),
            servicio_min=10, prioridad=rnd.choice([1, 2, 2, 3]),
        ))
    emisiones = [0.298, 0.201, 0.036]  # diésel 9 km/L, GLP 7,5 km/L, eléctrico 5,5 km/kWh
    vehiculos = [VehiculoRecurso(id=k + 1, capacidad_kg=rnd.choice([600, 1000, 1500]), emision_kg_km=emisiones[k % 3])
                 for k in range(n_vehiculos)]
    return Instancia(
        DEPOSITO, pedidos, vehiculos, zonas_riesgo=_zonas("RIESGO"), zonas_sensibles=_zonas("SENSIBLE"),
        zonas_neblina=_zonas("NEBLINA"), invierno=True,
    )


def _medir(nombre: str, generar, limite: int, repeticiones: int) -> dict:
    tiempos, sin_asignar = [], []
    for r in range(repeticiones):
        inst = generar(r)
        t0 = time.perf_counter()
        plan = resolver(inst, limite)
        tiempos.append(time.perf_counter() - t0)
        sin_asignar.append(len(plan.no_asignados))
        print(f"{nombre} {r + 1}: {tiempos[-1]:.1f} s · {len(plan.rutas)} rutas · {plan.distancia_total_km:.1f} km · "
              f"{plan.co2_total_kg:.2f} kg CO2 · sin asignar {len(plan.no_asignados)}")
    p95 = sorted(tiempos)[max(0, round(0.95 * len(tiempos)) - 1)]
    return {"escenario": nombre, "pedidos": len(inst.pedidos), "vehiculos": len(inst.vehiculos), "limite_s": limite,
            "repeticiones": repeticiones, "promedio_s": round(statistics.mean(tiempos), 1), "p95_s": round(p95, 1),
            "max_s": round(max(tiempos), 1), "max_sin_asignar": max(sin_asignar)}


def main() -> None:
    limite = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    repeticiones = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    resultados = [
        _medir("planificacion", instancia, limite, repeticiones),
        _medir("reoptimizacion", lambda r: instancia(r, 100, 14), LIMITE_REOPTIMIZACION_S, repeticiones),
    ]
    print(json.dumps(resultados, ensure_ascii=False))


if __name__ == "__main__":
    main()
