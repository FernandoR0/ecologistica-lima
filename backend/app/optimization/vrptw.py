"""Motor VRPTW + Green VRP con Google OR-Tools y la metaheurística Búsqueda Tabú (RF-03).

Restricciones duras:
- Capacidad de cada vehículo en peso (kg) y volumen (m³) (RF-03).
- Jornada máxima del conductor, reservando 60 min de descanso cuando supera 4 horas (RES-04).
- Zona restringida del Centro Histórico: los vehículos no permitidos no atienden esos pedidos (RF-01).
- Vías sin pavimentar: los vehículos pesados (más de 1 000 kg de capacidad) no atienden esos pedidos (RES-12).

Restricciones blandas (con costo):
- Ventana de entrega: se permite llegar hasta `tardanza_max_min` tarde con una penalidad por minuto (RF-03).
- Tramos que atraviesan zonas de riesgo: su costo se multiplica por 1,5 (RES-10, RES-10).
- Tramos que atraviesan zonas sensibles (colegios, hospitales, parques): costo × 1,2 para reducir ruido (RES-03).
- En invierno (junio a setiembre), tramos por zonas de neblina: costo × 1,3, y de 6:00 a 8:00 se recorren un 25 %
  más lento en la simulación (RES-11).

Objetivo (Green VRP), minimizado a la vez:
    Σ distancia × (1 + peso_co2 × emisión_relativa) × riesgo × sensible × neblina  (distancia, combustible y CO₂,
                                                                                     proporcionales a los km)
  + peso_tiempo × Σ minutos de viaje (con el perfil de hora punta) y de servicio  (tiempo)
  + penalidad_tardanza × Σ minutos de retraso sobre la ventana                     (ventanas de tiempo)
  + penalidad por pedido no atendido según prioridad y tipo de producto (RF-02).

Hora punta (RF-03, RNF-01): el tiempo de viaje que ve la búsqueda usa, para cada vehículo, la velocidad media
armónica de su jornada con el perfil de Lima (25 km/h normal, 15 km/h de 7:00 a 9:00 y de 17:00 a 20:00). Tras
resolver, una simulación minuto a minuto recalcula las llegadas con el perfil, inserta los descansos y calcula
distancia, tiempo y congestión de cada tramo (RF-04). Si una ruta simulada supera la jornada del conductor, se
reduce el tope de jornada de ese vehículo y se vuelve a resolver (hasta 2 reparaciones dentro del mismo límite de
tiempo). Si se entrega `tiempos_tramo`, los
tramos con dato de tráfico en tiempo real (Google Routes API, RF-03) usan esa duración y su color de congestión
en lugar del perfil.

El módulo es puro: no conoce la base de datos ni HTTP (la consulta de tráfico se inyecta como función).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

from ortools.constraint_solver import pywrapcp, routing_enums_pb2

from app.optimization.geo import matriz_distancias_km, nivel_congestion, tramo_cruza, velocidad_en

HORIZONTE_MIN = 24 * 60
ESPERA_MAX_MIN = 240
PENALIZACION_BASE = 10_000_000
CONDUCCION_ANTES_DE_DESCANSO = 240  # minutos (RES-04)
DESCANSO_MIN = 60
CAPACIDAD_MAX_SIN_PAVIMENTAR_KG = 1000  # RES-12: por encima de este valor el vehículo se considera pesado
NEBLINA_DESDE_MIN, NEBLINA_HASTA_MIN = 6 * 60, 8 * 60  # RES-11
DEMORA_NEBLINA = 1.25
PESO_PRIORIDAD = {1: 3, 2: 2, 3: 1}  # express · estándar · económico
# Tráfico real: duración con tráfico / sin tráfico. Hasta 1,25 verde, hasta 1,6 amarillo, más es rojo.
RELACION_AMARILLO, RELACION_ROJO = 1.25, 1.6

# Recibe [(puntos de la ruta, minuto de salida)] y devuelve por ruta una lista de (minutos, relación) por tramo
TiemposTramo = Callable[[list[tuple[list[tuple[float, float]], int]]], list[list[tuple[int, float] | None] | None]]


def congestion_por_relacion(relacion: float) -> str:
    if relacion < RELACION_AMARILLO:
        return "VERDE"
    return "AMARILLO" if relacion < RELACION_ROJO else "ROJO"


@dataclass(frozen=True)
class PedidoNodo:
    id: int
    lat: float
    lng: float
    peso_kg: float
    ventana_inicio: int  # minutos desde medianoche
    ventana_fin: int
    servicio_min: int = 10
    prioridad: int = 2  # 1 express · 2 estándar · 3 económico
    volumen_m3: float = 0.0
    perecedero: bool = False
    en_zona_restringida: bool = False
    en_via_no_pavimentada: bool = False


@dataclass(frozen=True)
class VehiculoRecurso:
    id: int
    capacidad_kg: float
    emision_kg_km: float
    inicio_min: int = 8 * 60
    jornada_max_min: int = 8 * 60
    conductor_id: int | None = None
    origen: tuple[float, float] | None = None  # punto de partida propio del conductor
    volumen_m3: float = 1_000.0
    puede_entrar_centro: bool = True

    @property
    def puede_via_no_pavimentada(self) -> bool:
        return self.capacidad_kg <= CAPACIDAD_MAX_SIN_PAVIMENTAR_KG


@dataclass
class Instancia:
    deposito: tuple[float, float]
    pedidos: list[PedidoNodo]
    vehiculos: list[VehiculoRecurso]
    velocidad_kmh: float = 25.0
    velocidad_punta_kmh: float = 15.0
    factor_vial: float = 1.3
    peso_co2: float = 1.0
    # Punto de partida distinto del depósito (re-optimización en ruta, RF-07)
    origen: tuple[float, float] | None = None
    zonas_riesgo: list[list[list[float]]] = field(default_factory=list)
    multiplicador_riesgo: float = 1.5
    zonas_sensibles: list[list[list[float]]] = field(default_factory=list)
    multiplicador_sensible: float = 1.2
    zonas_neblina: list[list[list[float]]] = field(default_factory=list)
    multiplicador_neblina: float = 1.3
    invierno: bool = False  # junio a setiembre (RES-11)
    tardanza_max_min: int = 60
    penalidad_tardanza_min: int = 500  # equivale a 0,5 km de recorrido por minuto de retraso
    # Peso del tiempo en la función objetivo (unidades de costo por minuto de viaje; 1 000 = 1 km).
    # 70 ≈ sueldo del conductor por minuto (S/ 1 500 ÷ 12 480 min ≈ S/ 0,12) frente a S/ 1,71 por km
    # de combustible y mantenimiento.
    peso_tiempo: int = 70


@dataclass
class ParadaPlan:
    pedido_id: int
    orden: int
    llegada_min: int
    distancia_tramo_km: float = 0.0
    tiempo_tramo_min: int = 0
    congestion: str = "VERDE"
    fuera_ventana: bool = False


@dataclass
class RutaPlan:
    vehiculo_id: int
    conductor_id: int | None
    paradas: list[ParadaPlan]
    distancia_km: float
    co2_kg: float
    inicio_min: int
    fin_min: int
    partida: tuple[float, float] | None = None  # None = depósito
    descanso_min: int = 0

    @property
    def duracion_min(self) -> int:
        return self.fin_min - self.inicio_min


@dataclass
class Plan:
    estado: str  # FACTIBLE · SIN_SOLUCION · SIN_PEDIDOS
    rutas: list[RutaPlan] = field(default_factory=list)
    no_asignados: list[int] = field(default_factory=list)
    fuente_trafico: str = "PERFIL"  # PERFIL (hora punta) · GOOGLE (tiempo real)

    @property
    def distancia_total_km(self) -> float:
        return round(sum(r.distancia_km for r in self.rutas), 3)

    @property
    def co2_total_kg(self) -> float:
        return round(sum(r.co2_kg for r in self.rutas), 3)


def _viaje(distancia_km: float, salida_min: int, inst: Instancia) -> tuple[int, float]:
    """Simula el viaje minuto a minuto con el perfil de velocidad; devuelve (minutos, velocidad media)."""
    if distancia_km <= 0:
        return 0, inst.velocidad_kmh
    restante, minuto, exacto = distancia_km, 0, 0.0
    while restante > 1e-9 and minuto < HORIZONTE_MIN:
        avance = velocidad_en(salida_min + minuto, inst.velocidad_kmh, inst.velocidad_punta_kmh) / 60.0
        exacto += min(1.0, restante / avance)
        restante -= avance
        minuto += 1
    return minuto, distancia_km / (exacto / 60.0)


def _simular(
    nodos: list[int], inicio: int, inst: Instancia, dist, offset: int, niebla=None, reales=None,
) -> tuple[list[ParadaPlan], int, int]:
    """Recalcula llegadas con hora punta (o tráfico real si hay dato) y descansos.

    `nodos` incluye el inicio y el depósito final; `reales` trae (minutos, relación) por tramo o None.
    """
    reloj, desde_descanso, descanso_total = inicio, 0, 0
    paradas: list[ParadaPlan] = []
    for k, (a, b) in enumerate(zip(nodos, nodos[1:], strict=False)):
        if desde_descanso >= CONDUCCION_ANTES_DE_DESCANSO:
            reloj += DESCANSO_MIN
            descanso_total += DESCANSO_MIN
            desde_descanso = 0
        dato = reales[k] if reales else None
        if dato:
            minutos = dato[0]
            congestion = congestion_por_relacion(dato[1])
        else:
            minutos, vel = _viaje(dist[a][b], reloj, inst)
            congestion = nivel_congestion(vel)
        if niebla and niebla[a][b] and NEBLINA_DESDE_MIN <= reloj < NEBLINA_HASTA_MIN:
            minutos = math.ceil(minutos * DEMORA_NEBLINA)
            if not dato:
                congestion = nivel_congestion(vel / DEMORA_NEBLINA)
        reloj += minutos
        desde_descanso += minutos
        if b < offset:
            continue  # regreso al depósito
        p = inst.pedidos[b - offset]
        llegada = max(reloj, p.ventana_inicio)
        desde_descanso += llegada - reloj  # la espera también cuenta como tiempo en ruta
        paradas.append(
            ParadaPlan(
                pedido_id=p.id, orden=len(paradas) + 1, llegada_min=llegada,
                distancia_tramo_km=round(dist[a][b], 3), tiempo_tramo_min=minutos,
                congestion=congestion, fuera_ventana=llegada > p.ventana_fin,
            )
        )
        reloj = llegada + p.servicio_min
        desde_descanso += p.servicio_min
    return paradas, reloj, descanso_total


def _multiplicadores(puntos, zonas, valor: float) -> list[list[float]]:
    """Matriz con `valor` en los tramos que atraviesan alguna de las zonas y 1,0 en el resto."""
    n = len(puntos)
    m = [[1.0] * n for _ in range(n)]
    if zonas:
        for i in range(n):
            for j in range(n):
                if i != j and any(tramo_cruza(puntos[i], puntos[j], z) for z in zonas):
                    m[i][j] = valor
    return m


def velocidad_media_kmh(inicio_min: int, duracion_min: int, inst: Instancia) -> float:
    """Velocidad media armónica entre `inicio_min` y `inicio_min + duracion_min` con el perfil de hora punta."""
    minutos = max(1, duracion_min)
    inversa = sum(
        1.0 / velocidad_en(inicio_min + k, inst.velocidad_kmh, inst.velocidad_punta_kmh) for k in range(minutos)
    )
    return minutos / inversa


def resolver(inst: Instancia, limite_segundos: int = 30, tiempos_tramo: TiemposTramo | None = None) -> Plan:
    """Resuelve la instancia y devuelve el plan de rutas.

    `tiempos_tramo` (opcional) consulta el tráfico en tiempo real de todas las rutas encontradas.
    """
    if not inst.pedidos:
        return Plan(estado="SIN_PEDIDOS")
    if not inst.vehiculos:
        return Plan(estado="SIN_SOLUCION", no_asignados=[p.id for p in inst.pedidos])

    # Nodos: 0 = depósito, luego un nodo por cada punto de partida distinto, luego los pedidos.
    # Cada vehículo sale de su propio punto de partida (RF-08), del origen de la re-optimización
    # (RF-07) o del depósito, y siempre termina en el depósito.
    puntos = [inst.deposito]
    inicios: list[int] = []
    for veh in inst.vehiculos:
        partida = veh.origen or inst.origen
        if partida is None:
            inicios.append(0)
            continue
        if partida not in puntos:
            puntos.append(partida)
        inicios.append(puntos.index(partida))
    offset = len(puntos)
    puntos += [(p.lat, p.lng) for p in inst.pedidos]
    dist = matriz_distancias_km(puntos, inst.factor_vial)
    riesgo = _multiplicadores(puntos, inst.zonas_riesgo, inst.multiplicador_riesgo)
    sensible = _multiplicadores(puntos, inst.zonas_sensibles, inst.multiplicador_sensible)
    zonas_niebla = inst.zonas_neblina if inst.invierno else []
    neblina = _multiplicadores(puntos, zonas_niebla, inst.multiplicador_neblina)
    niebla = [[m > 1.0 for m in fila] for fila in neblina] if zonas_niebla else None
    modelo = _Modelo(inst, puntos, inicios, offset, dist, riesgo, sensible, neblina)

    # Presupuesto de tiempo: 70 % para la búsqueda principal y el resto para hasta 2 reparaciones de jornada
    limite = max(1, int(limite_segundos))
    principal = max(1, int(limite * 0.7))
    reparacion = max(1, int(limite * 0.15))
    recortes = [0] * len(inst.vehiculos)
    for intento in range(3):
        resultado = modelo.resolver(principal if intento == 0 else reparacion, recortes)
        if resultado is None:
            return Plan(estado="SIN_SOLUCION", no_asignados=[p.id for p in inst.pedidos])
        usadas, no_asignados = resultado
        simuladas = [_simular(nodos, ini, inst, dist, offset, niebla) for _, nodos, ini in usadas]
        excesos = [
            (v_idx, fin - ini - inst.vehiculos[v_idx].jornada_max_min)
            for (v_idx, _, ini), (_, fin, _) in zip(usadas, simuladas, strict=True)
        ]
        excesos = [(v, e) for v, e in excesos if e > 0]
        if not excesos or intento == 2:
            break
        for v_idx, exceso in excesos:  # la ruta real (con hora punta y descansos) supera la jornada: se recorta
            recortes[v_idx] += exceso

    # Salida justo a tiempo: si la primera parada obliga a esperar, se sale más tarde mientras la simulación con hora
    # punta no agregue llegadas fuera de ventana (menos tiempo de motor encendido y de jornada del conductor)
    for k, (v_idx, nodos, ini) in enumerate(usadas):
        paradas, _, _ = simuladas[k]
        tardes = sum(p.fuera_ventana for p in paradas)
        espera = paradas[0].llegada_min - (ini + paradas[0].tiempo_tramo_min) if paradas else 0
        for retraso in range(espera, 0, -5):
            prueba = _simular(nodos, ini + retraso, inst, dist, offset, niebla)
            cabe = prueba[1] - (ini + retraso) <= inst.vehiculos[v_idx].jornada_max_min
            if cabe and sum(p.fuera_ventana for p in prueba[0]) <= tardes:
                usadas[k] = (v_idx, nodos, ini + retraso)
                simuladas[k] = prueba
                break

    plan = Plan(estado="FACTIBLE", no_asignados=no_asignados)
    # Tráfico en tiempo real de todas las rutas a la vez (RF-03); sin dato se usa el perfil de hora punta
    reales = tiempos_tramo([([puntos[n] for n in nodos], ini) for _, nodos, ini in usadas]) if tiempos_tramo else None
    if reales and any(reales):
        plan.fuente_trafico = "GOOGLE"

    for k, (v_idx, nodos, inicio_min) in enumerate(usadas):
        veh = inst.vehiculos[v_idx]
        tramos_reales = reales[k] if reales else None
        paradas, fin_min, descanso = (
            _simular(nodos, inicio_min, inst, dist, offset, niebla, tramos_reales) if tramos_reales else simuladas[k]
        )
        km = sum(dist[a][b] for a, b in zip(nodos, nodos[1:], strict=False))
        plan.rutas.append(
            RutaPlan(
                vehiculo_id=veh.id,
                conductor_id=veh.conductor_id,
                paradas=paradas,
                distancia_km=round(km, 3),
                co2_kg=round(km * veh.emision_kg_km, 3),
                inicio_min=inicio_min,
                fin_min=fin_min,
                partida=puntos[inicios[v_idx]] if inicios[v_idx] else None,
                descanso_min=descanso,
            )
        )
    return plan


class _Modelo:
    """Modelo de OR-Tools (VRPTW + Green VRP) resuelto con Búsqueda Tabú."""

    def __init__(self, inst: Instancia, puntos, inicios, offset, dist, riesgo, sensible, neblina):
        self.inst, self.puntos, self.inicios, self.offset = inst, puntos, inicios, offset
        self.dist, self.riesgo, self.sensible, self.neblina = dist, riesgo, sensible, neblina

    def resolver(self, limite_segundos: int, recortes: list[int]):
        """Devuelve ([(vehículo, nodos, minuto de salida)], ids no asignados) o None si no hay solución."""
        inst, offset, dist = self.inst, self.offset, self.dist
        riesgo, sensible, neblina = self.riesgo, self.sensible, self.neblina
        n, nv = len(self.puntos), len(inst.vehiculos)
        manager = pywrapcp.RoutingIndexManager(n, nv, self.inicios, [0] * nv)
        routing = pywrapcp.RoutingModel(manager)

        # Velocidad media de la jornada de cada vehículo con el perfil de hora punta de Lima
        velocidades = [round(velocidad_media_kmh(v.inicio_min, v.jornada_max_min, inst), 3) for v in inst.vehiculos]

        # --- Costo por vehículo (Green VRP) ---
        # distancia ponderada por emisiones (CO₂ y combustible), riesgo, ruido y neblina
        # + peso_tiempo × minutos de viaje (con hora punta) y de servicio
        emax = max(v.emision_kg_km for v in inst.vehiculos) or 1.0
        for v_idx, veh in enumerate(inst.vehiculos):
            factor = 1.0 + inst.peso_co2 * veh.emision_kg_km / emax

            def costo(i: int, j: int, f: float = factor, vel: float = velocidades[v_idx]) -> int:
                a, b = manager.IndexToNode(i), manager.IndexToNode(j)
                servicio = 0 if a < offset else inst.pedidos[a - offset].servicio_min
                minutos = servicio + dist[a][b] / vel * 60
                km = dist[a][b] * f * riesgo[a][b] * sensible[a][b] * neblina[a][b]
                return int(round(km * 1000 + inst.peso_tiempo * minutos))

            routing.SetArcCostEvaluatorOfVehicle(routing.RegisterTransitCallback(costo), v_idx)

        # --- Capacidad en peso (décimas de kg) y volumen (litros) ---
        def demanda_peso(i: int) -> int:
            nodo = manager.IndexToNode(i)
            return 0 if nodo < offset else math.ceil(inst.pedidos[nodo - offset].peso_kg * 10)

        def demanda_volumen(i: int) -> int:
            nodo = manager.IndexToNode(i)
            return 0 if nodo < offset else math.ceil(inst.pedidos[nodo - offset].volumen_m3 * 1000)

        routing.AddDimensionWithVehicleCapacity(
            routing.RegisterUnaryTransitCallback(demanda_peso), 0,
            [int(v.capacidad_kg * 10) for v in inst.vehiculos], True, "Capacidad",
        )
        routing.AddDimensionWithVehicleCapacity(
            routing.RegisterUnaryTransitCallback(demanda_volumen), 0,
            [int(v.volumen_m3 * 1000) for v in inst.vehiculos], True, "Volumen",
        )

        # --- Tiempo: servicio en el nodo de salida + viaje a la velocidad media de la jornada de cada vehículo ---
        callbacks: dict[float, int] = {}
        transitos = []
        for vel in velocidades:
            if vel not in callbacks:

                def tiempo(i: int, j: int, v: float = vel) -> int:
                    a, b = manager.IndexToNode(i), manager.IndexToNode(j)
                    servicio = 0 if a < offset else inst.pedidos[a - offset].servicio_min
                    return servicio + math.ceil(dist[a][b] / v * 60)

                callbacks[vel] = routing.RegisterTransitCallback(tiempo)
            transitos.append(callbacks[vel])

        routing.AddDimensionWithVehicleTransits(transitos, ESPERA_MAX_MIN, HORIZONTE_MIN, False, "Tiempo")
        t_dim = routing.GetDimensionOrDie("Tiempo")

        for k, p in enumerate(inst.pedidos):
            idx = manager.NodeToIndex(k + offset)
            # Ventana blanda: se puede llegar tarde con penalidad por minuto
            t_dim.CumulVar(idx).SetRange(
                p.ventana_inicio, min(p.ventana_fin + inst.tardanza_max_min, HORIZONTE_MIN)
            )
            t_dim.SetCumulVarSoftUpperBound(idx, p.ventana_fin, inst.penalidad_tardanza_min)
            peso = PESO_PRIORIDAD.get(max(1, min(3, p.prioridad)), 2) + (1 if p.perecedero else 0)
            routing.AddDisjunction([idx], PENALIZACION_BASE * peso)
            if p.en_zona_restringida or p.en_via_no_pavimentada:
                permitidos = [
                    v for v, veh in enumerate(inst.vehiculos)
                    if (veh.puede_entrar_centro or not p.en_zona_restringida)
                    and (veh.puede_via_no_pavimentada or not p.en_via_no_pavimentada)
                ]
                # Lista vacía en OR-Tools significa "todos": si nadie puede entrar, el pedido solo puede descartarse
                routing.VehicleVar(idx).SetValues([-1, *permitidos])

        for v_idx, veh in enumerate(inst.vehiculos):
            inicio = routing.Start(v_idx)
            t_dim.CumulVar(inicio).SetRange(veh.inicio_min, min(veh.inicio_min + ESPERA_MAX_MIN, HORIZONTE_MIN))
            # Se reserva el descanso obligatorio dentro de la jornada (1 h cada 4 h de conducción)
            reserva = DESCANSO_MIN if veh.jornada_max_min > CONDUCCION_ANTES_DE_DESCANSO else 0
            tope = veh.jornada_max_min - reserva - recortes[v_idx]
            t_dim.SetSpanUpperBoundForVehicle(max(30, tope), v_idx)
            routing.AddVariableMinimizedByFinalizer(t_dim.CumulVar(inicio))
            routing.AddVariableMinimizedByFinalizer(t_dim.CumulVar(routing.End(v_idx)))

        params = pywrapcp.DefaultRoutingSearchParameters()
        params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        # Metaheurística: Búsqueda Tabú (una de las que pide el caso: GA, Tabú, ACO o SA)
        params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.TABU_SEARCH
        params.time_limit.seconds = max(1, int(limite_segundos))

        solucion = routing.SolveWithParameters(params)
        if solucion is None:
            return None

        usadas: list[tuple[int, list[int], int]] = []
        for v_idx in range(nv):
            idx = routing.Start(v_idx)
            nodos = [manager.IndexToNode(idx)]
            while not routing.IsEnd(idx):
                idx = solucion.Value(routing.NextVar(idx))
                nodos.append(manager.IndexToNode(idx))
            if len(nodos) > 2:
                usadas.append((v_idx, nodos, solucion.Min(t_dim.CumulVar(routing.Start(v_idx)))))
        no_asignados = [
            p.id for k, p in enumerate(inst.pedidos)
            if solucion.Value(routing.NextVar(manager.NodeToIndex(k + offset))) == manager.NodeToIndex(k + offset)
        ]
        return usadas, no_asignados
