"""RF-03 rutas optimizadas · RF-04 datos para el mapa · RF-07 re-optimización."""

import base64
import binascii
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import gestion, get_current_user
from app.api.paginacion import Pagina, paginar, params_pagina
from app.core.config import settings
from app.core.tiempo import hora_actual, hoy
from app.db import get_db
from app.models import Conductor, Entrega, Incidente, Parada, Ruta, Usuario, Zona
from app.schemas import (
    EstadoRutaIn,
    EvidenciaIn,
    IncidenteIn,
    IncidenteOut,
    OptimizarIn,
    ParadaOut,
    ReporteConductorIn,
    ResultadoPlanOut,
    RutaOut,
    TrazadoOut,
)
from app.services import planificacion, trazado

router = APIRouter(prefix="/rutas", tags=["Rutas"])
MAX_FOTO_BYTES = 400 * 1024


def _respuesta(res: planificacion.Resultado) -> ResultadoPlanOut:
    km = sum(r.distancia_km for r in res.rutas)
    co2 = sum(r.co2_kg for r in res.rutas)
    return ResultadoPlanOut(
        estado=res.estado,
        rutas=[RutaOut.model_validate(r) for r in res.rutas],
        no_asignados=res.no_asignados,
        distancia_total_km=round(km, 3),
        co2_total_kg=round(co2, 3),
        ahorro_km=round(sum(r.distancia_base_km for r in res.rutas) - km, 3),
        ahorro_co2_kg=round(sum(r.co2_base_kg for r in res.rutas) - co2, 3),
        tiempo_calculo_ms=res.tiempo_calculo_ms,
        rutas_reemplazadas=res.rutas_reemplazadas,
        fuente_trafico=res.fuente_trafico,
    )


@router.post("/optimizar", response_model=ResultadoPlanOut)
def optimizar(datos: OptimizarIn, db: Session = Depends(get_db), _=Depends(gestion)):
    try:
        res = planificacion.planificar(db, datos.fecha or hoy(), datos.pedido_ids, datos.limite_segundos)
    except planificacion.PlanificacionError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from None
    return _respuesta(res)


def _con_relaciones(q):
    # Carga paradas, pedidos, vehiculo y conductor en pocas consultas (evita el problema N+1)
    return q.options(
        selectinload(Ruta.paradas).selectinload(Parada.pedido),
        selectinload(Ruta.paradas).selectinload(Parada.entrega),
        selectinload(Ruta.vehiculo),
        selectinload(Ruta.conductor),
    )


@router.get("", response_model=list[RutaOut])
def listar(
    response: Response,
    fecha: date | None = None,
    estado: str | None = Query(None, description="Uno o varios separados por coma: PLANIFICADA,EN_CURSO"),
    vigentes: bool = Query(False, description="Solo las rutas de hoy (hora de Lima) y las que siguen en curso"),
    p: Pagina = Depends(params_pagina),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = select(Ruta).order_by(Ruta.id.desc())
    if fecha:
        q = q.where(Ruta.fecha == fecha)
    if estado:
        q = q.where(Ruta.estado.in_([e.strip().upper() for e in estado.split(",")]))
    if vigentes:
        q = q.where(_vigente())
    return paginar(db, _con_relaciones(q), p, response)


def _vigente():
    """Ruta de hoy sin terminar, o una ruta en curso de un día anterior que el conductor todavía no cierra."""
    return or_(
        and_(Ruta.fecha >= hoy(), Ruta.estado.in_(("PLANIFICADA", "EN_CURSO"))),
        Ruta.estado == "EN_CURSO",
    )


@router.get("/mias", response_model=list[RutaOut])
def mis_rutas(db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)):
    """Rutas del conductor autenticado (vista móvil del conductor)."""
    conductor = db.scalar(select(Conductor).where(Conductor.usuario_id == user.id))
    if conductor is None:
        return []
    return db.scalars(
        _con_relaciones(
            select(Ruta).where(Ruta.conductor_id == conductor.id, _vigente()).order_by(Ruta.fecha, Ruta.id)
        )
    ).all()


@router.post("/mias/{ruta_id}/reporte", response_model=ResultadoPlanOut)
def reportar(ruta_id: int, datos: ReporteConductorIn, db: Session = Depends(get_db),
             user: Usuario = Depends(get_current_user)):
    """RES-09 / RES-10 · El conductor reporta tráfico, un accidente, una zona insegura o una avería y su ruta se
    re-optimiza. Solo puede reportar sobre su propia ruta (RES-08: acceso mínimo necesario)."""
    conductor = db.scalar(select(Conductor).where(Conductor.usuario_id == user.id))
    ruta = db.get(Ruta, ruta_id)
    if conductor is None or ruta is None or ruta.conductor_id != conductor.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No tienes una ruta con ese número")
    try:
        res = planificacion.reoptimizar(
            db, ruta_id, datos.tipo, hora_actual(), datos.demora_min, [],
            descripcion=f"Reporte del conductor: {datos.descripcion or datos.tipo}"[:250], usuario_id=user.id,
        )
    except planificacion.PlanificacionError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from None
    return _respuesta(res)


@router.get("/{ruta_id}", response_model=RutaOut)
def obtener(ruta_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    ruta = db.get(Ruta, ruta_id)
    if ruta is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ruta no existe")
    return ruta


@router.get("/{ruta_id}/trazado", response_model=TrazadoOut)
def trazado_ruta(ruta_id: int, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)):
    """RF-04 / RES-10 · Trazado de la ruta por las calles (OSRM) con rutas alternas más seguras.

    Cada tramo va de la partida (casa del conductor, última entrega o depósito) a cada parada y de vuelta al
    depósito. Los tramos que atraviesan una zona de riesgo se reemplazan por una alterna más segura si existe.
    El conductor solo puede pedir el trazado de su propia ruta (RES-08)."""
    ruta = db.get(Ruta, ruta_id)
    if ruta is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ruta no existe")
    if user.rol == "CONDUCTOR":
        conductor = db.scalar(select(Conductor).where(Conductor.usuario_id == user.id))
        if conductor is None or ruta.conductor_id != conductor.id:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Ruta no existe")
    deposito = (settings.DEPOT_LAT, settings.DEPOT_LNG)
    partida = (ruta.partida_lat, ruta.partida_lng) if ruta.partida_lat is not None else deposito
    paradas = sorted(ruta.paradas, key=lambda p: p.orden)
    puntos = [partida, *[(p.pedido.lat, p.pedido.lng) for p in paradas], deposito]
    zonas = [
        {"nombre": z.nombre, "poligono": z.poligono}
        for z in db.scalars(select(Zona).where(Zona.tipo == "RIESGO", Zona.activa.is_(True)))
    ]
    return trazado.trazar(puntos, zonas)


@router.patch("/{ruta_id}/estado", response_model=RutaOut)
def cambiar_estado(ruta_id: int, datos: EstadoRutaIn, db: Session = Depends(get_db), _=Depends(gestion)):
    ruta = obtener(ruta_id, db)
    ruta.estado = datos.estado
    if datos.estado == "COMPLETADA":
        for p in ruta.paradas:
            p.estado = "ENTREGADA"
            p.pedido.estado = "ENTREGADO"
    db.commit()
    return ruta


@router.post("/{ruta_id}/reoptimizar", response_model=ResultadoPlanOut)
def reoptimizar(ruta_id: int, inc: IncidenteIn, db: Session = Depends(get_db), user: Usuario = Depends(gestion)):
    try:
        res = planificacion.reoptimizar(
            db, ruta_id, inc.tipo, inc.hora_actual, inc.demora_min, inc.paradas_completadas,
            pedido_id=inc.pedido_id, descripcion=inc.descripcion, usuario_id=user.id,
        )
    except planificacion.PlanificacionError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from None
    return _respuesta(res)


@router.get("/{ruta_id}/incidentes", response_model=list[IncidenteOut])
def incidentes(ruta_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Incidentes registrados sobre la ruta (trazabilidad de la re-optimización)."""
    return db.scalars(select(Incidente).where(Incidente.ruta_id == ruta_id).order_by(Incidente.id)).all()


def _parada_propia(db: Session, ruta_id: int, parada_id: int, user: Usuario, *, lectura: bool = False) -> Parada:
    """La parada existe en la ruta; el conductor solo accede a la suya y el auditor solo consulta."""
    parada = db.get(Parada, parada_id)
    if parada is None or parada.ruta_id != ruta_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Parada no existe en esta ruta")
    if user.rol == "AUDITOR" and not lectura:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene permisos para esta acción")
    if user.rol == "CONDUCTOR":
        conductor = db.scalar(select(Conductor).where(Conductor.usuario_id == user.id))
        if conductor is None or parada.ruta.conductor_id != conductor.id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Solo puede marcar entregas de su propia ruta")
    return parada


@router.put("/{ruta_id}/paradas/{parada_id}/evidencia", response_model=ParadaOut)
def subir_evidencia(ruta_id: int, parada_id: int, datos: EvidenciaIn, db: Session = Depends(get_db),
                    user: Usuario = Depends(get_current_user)):
    """RNF-05 · Foto que confirma una entrega ya marcada (sugerencia de un repartidor en la prueba SUS)."""
    parada = _parada_propia(db, ruta_id, parada_id, user)
    if parada.entrega is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Primero marque la entrega como realizada")
    cabecera, contenido = datos.imagen.split(",", 1)
    try:
        foto = base64.b64decode(contenido, validate=True)
    except binascii.Error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "La imagen no es válida") from None
    if len(foto) > MAX_FOTO_BYTES:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "La foto supera 400 KB")
    parada.entrega.foto = foto
    parada.entrega.foto_tipo = cabecera.removeprefix("data:").removesuffix(";base64")
    db.commit()
    db.refresh(parada)
    return parada


@router.get("/{ruta_id}/paradas/{parada_id}/evidencia", response_class=Response,
            responses={200: {"content": {"image/jpeg": {}}}})
def ver_evidencia(ruta_id: int, parada_id: int, db: Session = Depends(get_db),
                  user: Usuario = Depends(get_current_user)):
    """Foto de la entrega para el planificador, el auditor o el propio conductor."""
    parada = _parada_propia(db, ruta_id, parada_id, user, lectura=True)
    if parada.entrega is None or not parada.entrega.foto_tipo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "La entrega no tiene foto")
    return Response(parada.entrega.foto, media_type=parada.entrega.foto_tipo,
                    headers={"Cache-Control": "private, max-age=3600"})


@router.patch("/{ruta_id}/paradas/{parada_id}/entregada", response_model=ParadaOut)
def marcar_entregada(ruta_id: int, parada_id: int, db: Session = Depends(get_db),
                     user: Usuario = Depends(get_current_user)):
    """RNF-05 · El conductor (solo en su ruta) o el planificador marca una entrega como realizada."""
    parada = _parada_propia(db, ruta_id, parada_id, user)
    parada.estado = "ENTREGADA"
    parada.pedido.estado = "ENTREGADO"
    if parada.entrega is None:
        db.add(Entrega(parada=parada, usuario_id=user.id))
    ruta = parada.ruta
    if ruta.estado == "PLANIFICADA":
        ruta.estado = "EN_CURSO"
    if all(p.estado == "ENTREGADA" for p in ruta.paradas):
        ruta.estado = "COMPLETADA"
    db.commit()
    return parada
