[← Índice de documentación](../README.md)

# Requerimientos funcionales (RF-01 a RF-10)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

Cada requisito tiene la descripción del caso, su ampliación para Lima Este, criterios de aceptación verificables (CA) y
dónde se comprueban. Estado: ✔ implementado y probado · ◐ implementado con una limitación declarada.

---

## RF-01 Gestión de flota ✔

**Descripción.** Registrar vehículos con placa, tipo (camioneta, furgón, moto), capacidad (kg y m³), combustible,
rendimiento, factor de emisión de CO₂ (kg/km), año de fabricación, valor de adquisición y seguros (SOAT + vehicular).

**Ampliación para Lima.** En Lima circulan vehículos de más de 15 años con alto factor de emisión. Un vehículo diésel con
más de 15 años queda marcado como restringido en el Centro Histórico y el motor no le asigna pedidos de esa zona. La
placa también define el día de restricción vehicular (D.S. N.º 033-2012-MTC).

| CA | Criterio | Prueba |
|---|---|---|
| CA-01.1 | El factor de emisión se calcula solo: factor del combustible ÷ rendimiento (diésel 2,68 kg/L, GNV 1,93 kg/m³, GLP 1,51 kg/L, gasolina 2,31 kg/L, eléctrico 0,20 kg/kWh) | `test_motor.py::test_factor_de_emision_por_rendimiento`, `test_api.py::test_crud_vehiculo_factor_y_duplicado` |
| CA-01.2 | La placa es única; una placa repetida se rechaza con un mensaje claro | `test_api.py::test_crud_vehiculo_factor_y_duplicado`, E2E `gestion.spec.ts` |
| CA-01.3 | Un diésel de más de 15 años no recibe pedidos dentro del Centro Histórico | `test_motor.py::test_zona_restringida_solo_vehiculos_permitidos`, `test_api.py::test_vehiculo_antiguo_restringido_en_centro` |
| CA-01.4 | Un vehículo con pedidos pendientes no se puede desactivar | `test_gestion_pedidos.py::test_no_desactiva_vehiculo_conductor_ni_cliente_con_trabajo_pendiente` |

## RF-02 Gestión de pedidos ✔

**Descripción.** Registrar pedidos con cliente, dirección, coordenadas GPS, peso, volumen, ventana de entrega, prioridad
(express, estándar, económico) y tipo de producto (perecedero, no perecedero).

**Ampliación para Lima.** En SJL muchas direcciones no tienen nomenclatura ("Altura de la cuadra 20, Mz. C, Lote 5"). El
pedido acepta un **punto de referencia** ("frente a la bodega 'El Ahorro'") y la ubicación se obtiene de tres formas:
buscando la dirección o un lugar conocido (OpenStreetMap, limitado a Lima Este), tocando el mapa o escribiendo las
coordenadas.

| CA | Criterio | Prueba |
|---|---|---|
| CA-02.1 | El código del pedido (PED-0001…) lo asigna el sistema | `test_gestion_pedidos.py::test_codigo_de_pedido_automatico` |
| CA-02.2 | Si el pedido no trae dirección, ubicación, referencia o ventana, toma las del cliente | E2E `gestion.spec.ts` |
| CA-02.3 | Coordenadas fuera de Lima Este se rechazan (lat -12.12 a -11.85, lng -77.10 a -76.78) | `test_api.py::test_validaciones_de_pedido` |
| CA-02.4 | Una ventana que termina antes de empezar, o un pedido que no cabe en ningún vehículo, se avisa en el formulario | E2E `gestion.spec.ts` |
| CA-02.5 | Cancelar un pedido que está en una ruta re-optimiza la ruta sin él; un pedido entregado no se cancela | `test_gestion_pedidos.py::test_cancelar_desde_pedidos_saca_el_pedido_de_su_ruta` |

## RF-03 Generación de rutas optimizadas ✔ / ◐

**Descripción.** Metaheurística que calcule rutas considerando distancia, tiempo, combustible, CO₂, penalidad por
entregas tardías y descanso obligatorio de los conductores.

**Ampliación para Lima.** Se usa **Búsqueda Tabú** (estrategia `TABU_SEARCH` de Google OR-Tools) sobre
un VRPTW con costo Green VRP. Se incorporan: restricción por último dígito de placa, Centro Histórico, zonas de riesgo,
zonas sensibles, neblina de invierno, vías sin pavimentar, hora punta, jornada de 8 h con descanso de 1 h cada 4 h y el
punto de partida de cada conductor.

**Función objetivo (minimizada a la vez):**

`Σ km × (1 + peso_CO₂ × emisión relativa del vehículo) × riesgo × sensible × neblina` (distancia, combustible y CO₂)
`+ peso_tiempo × Σ minutos de viaje con hora punta y de servicio` (tiempo)
`+ penalidad × Σ minutos de retraso sobre la ventana` (ventanas de tiempo)
`+ penalidad por pedido no atendido según prioridad y tipo de producto`.

El tiempo de viaje que usa la búsqueda sale de la velocidad media de la jornada de cada vehículo con el perfil de hora
punta de Lima. Después, una simulación minuto a minuto calcula las llegadas reales con la hora punta, la neblina y los
descansos; si una ruta supera la jornada del conductor, el motor recorta el tope de ese vehículo y vuelve a resolver.
Si la primera entrega obliga a esperar, el vehículo sale más tarde (justo a tiempo) para no gastar jornada esperando.

| CA | Criterio | Prueba |
|---|---|---|
| CA-03.1 | Ningún vehículo supera su capacidad en kg ni en m³ | `test_motor.py::test_respeta_capacidad_en_peso / _en_volumen` |
| CA-03.2 | Las llegadas respetan la ventana; una llegada tarde se permite con penalidad y se marca | `test_respeta_ventanas_horarias`, `test_llegada_tarde_se_permite_con_penalidad_y_se_marca` |
| CA-03.3 | Con la misma distancia, el motor prefiere el vehículo que emite menos CO₂ | `test_green_vrp_prefiere_vehiculo_menos_contaminante` |
| CA-03.4 | Se inserta 1 h de descanso al pasar 4 h de conducción y no se supera la jornada | `test_descanso_de_una_hora_cada_cuatro_horas`, `test_jornada_maxima_del_conductor` |
| CA-03.5 | El vehículo cuya placa está restringida ese día no entra al plan | `test_consigna.py::test_regla_de_placa_excluye_vehiculos_del_dia` |
| CA-03.6 | Un vehículo de más de 1 000 kg no atiende pedidos en vías sin pavimentar | `test_via_sin_pavimentar_solo_vehiculos_livianos` |
| CA-03.7 | En invierno, entre 6:00 y 8:00, los tramos por zonas de neblina tardan más | `test_neblina_solo_en_invierno_y_temprano` |
| CA-03.8 | 150 pedidos y 15 vehículos se resuelven en ≤ 45 s | `scripts/prueba_carga.py` (máximo 29,4 s) |
| CA-03.12 | Con la misma distancia y emisiones, el motor prefiere el vehículo que tarda menos (el tiempo está en la función objetivo) | `test_motor.py::test_el_tiempo_esta_en_la_funcion_objetivo` |
| CA-03.13 | Ninguna ruta simulada con hora punta y descansos supera la jornada del conductor | `test_motor.py::test_la_ruta_simulada_con_hora_punta_no_supera_la_jornada`, `test_velocidad_media_con_hora_punta` |
| CA-03.14 | Si el primer cliente recibe más tarde, el vehículo sale justo a tiempo y no a esperar | `test_motor.py::test_sale_justo_a_tiempo_para_la_primera_ventana` |
| CA-03.9 | Los pedidos que no caben se listan como "sin asignar" sin romper el plan | `test_descarta_pedido_imposible_sin_romper_plan` |
| CA-03.10 | Con clave de Google, cada tramo usa el tiempo con tráfico real y su color sale de la relación con y sin tráfico | `test_trafico.py::test_motor_usa_el_tiempo_real_de_cada_tramo`, `test_api_planifica_con_trafico_real` |
| CA-03.11 | Sin clave o sin respuesta de Google, el plan se genera igual con el perfil de hora punta | `test_trafico.py::test_sin_respuesta_de_google_se_usa_el_perfil`, `test_api_sin_clave_informa_perfil` |

**Tráfico en tiempo real (Google Maps Routes API), implementado sin activar.** Después de optimizar, cada ruta se consulta a Google con sus
paradas como puntos intermedios y la preferencia `TRAFFIC_AWARE`. Google devuelve por tramo la duración con el tráfico
actual y sin tráfico; con ella se recalculan llegadas, ventanas y congestión de cada tramo, incluidos los corredores más
cargados (Av. Próceres de la Independencia, Av. Fernando Belaúnde Terry, Panamericana Norte) cuando la ruta pasa por
ellos. Colores: verde si el tramo tarda menos de 1,25 veces lo normal, amarillo hasta 1,6 veces y rojo por encima. Si
la fecha del plan es futura, Google entrega el tráfico previsto para la hora de salida. Las rutas se consultan en
paralelo. La pantalla Rutas indica la fuente usada ("tráfico en tiempo real" o "perfil de hora punta").

**Limitación declarada.** La integración está programada y probada con respuestas simuladas de Google, pero no se activó
en la demostración: Google exige completar un perfil de facturación con tarjeta y un prepago antes de habilitar
Routes API, y ese trámite no se completó. Sin clave, el sistema usa el perfil de hora punta y los reportes
manuales de planificador y conductores (RES-09). Para activarlo basta con poner la clave en `GOOGLE_MAPS_API_KEY`
(ver el manual de administrador).

Waze for Cities y SIMAT no se usan porque exigen un convenio con una entidad pública.

## RF-04 Visualización de rutas en mapa ✔

**Descripción.** Mapa interactivo (Leaflet + OpenStreetMap) con trazado de ruta, puntos de entrega, tiempo por tramo y
congestión (verde, amarillo, rojo).

**Ampliación para Lima.** El mapa dibuja los límites distritales de SJL, El Agustino, Santa Anita y Ate, y las zonas de
riesgo (Ciudad Satélite de Santa Anita, cerros de SJL), sensibles, de neblina, sin pavimentar y el Centro Histórico, con
una leyenda. Las rutas se dibujan **por las calles** (OSRM con datos de OpenStreetMap). Si un tramo pasa por una
zona de riesgo, el sistema pide rutas alternativas para ese tramo y **sugiere la alterna más segura** (la que menos pasa
por la zona sin alargar el tramo más de 50 %), la dibuja con un trazo azul y lo explica debajo del mapa; si no hay
alterna, avisa que el tramo pasa por la zona. El motor, además, encarece los tramos por zonas de riesgo (× 1,5).

| CA | Criterio | Prueba |
|---|---|---|
| CA-04.1 | Cada ruta se dibuja con paradas numeradas y tramos coloreados por congestión | E2E `rutas.spec.ts`, `rutas.test.tsx` |
| CA-04.2 | Cada parada muestra hora estimada, distancia y minutos del tramo | `test_motor.py::test_tramos_con_tiempo_y_congestion` |
| CA-04.3 | El mapa muestra distritos y zonas con su leyenda | `rutas.test.tsx` (MapaRutas) |
| CA-04.4 | Si el mapa base no carga, las rutas y paradas siguen visibles con un aviso | `rutas.test.tsx` |
| CA-04.5 | Cada tramo se dibuja por las calles; si el servicio de rutas no responde, en línea recta | `test_trazado.py::test_tramo_por_calles_y_alterna_segura`, `test_sin_osrm_se_dibuja_en_linea_recta` |
| CA-04.6 | Un tramo que cruza una zona de riesgo se reemplaza por una alterna más segura, o se avisa si no la hay | `test_trazado.py::test_tramo_por_calles_y_alterna_segura`, `test_sin_alterna_avisa_que_cruza_riesgo`, `rutas.test.tsx` |
| CA-04.7 | El conductor solo ve el trazado de su propia ruta | `test_trazado.py::test_api_trazado_y_acceso_del_conductor` |

## RF-05 Dashboard de indicadores ✔

**Descripción.** Distancia total, CO₂, combustible ahorrado, cumplimiento de ventanas, ahorro frente a la ruta
secuencial y equivalente ambiental.

**Ampliación para Lima.** Los mensajes están en lenguaje sencillo ("Has ahorrado S/ 8.22 en combustible hoy") y el
equivalente ambiental se expresa en árboles del Parque Zonal Huáscar. La línea base es la misma ruta en el orden en que
se registraron los pedidos.

| CA | Criterio | Prueba |
|---|---|---|
| CA-05.1 | El dashboard muestra los seis indicadores del día | `paneles.test.tsx` |
| CA-05.2 | El ahorro se calcula contra la ruta secuencial con las mismas paradas | `test_api.py::test_flujo_optimizar_reoptimizar_indicadores` |
| CA-05.3 | El mensaje de ahorro usa soles y lenguaje cotidiano | `paneles.test.tsx` |

## RF-06 Reportes de sostenibilidad ✔

**Descripción.** PDF descargable con CO₂ por ruta, costo del ciclo de vida de la flota (combustible + mantenimiento +
depreciación + seguros + sueldo del conductor, RES-01), créditos de carbono y avance a cero carbono neto.

**Ampliación para Lima.** Diésel a S/ 17,50 el galón, GNV a S/ 12,50 el m³, mantenimiento S/ 1,20 por km y depreciación
del 20 % anual. Los precios son parámetros del administrador.

| CA | Criterio | Prueba |
|---|---|---|
| CA-06.1 | El PDF se descarga para un rango de fechas | E2E `rutas.spec.ts` |
| CA-06.2 | El costo del ciclo de vida separa combustible, mantenimiento, depreciación, seguros y sueldo del conductor (S/ 1 500 al mes prorrateado) por vehículo | `test_consigna.py::test_reporte_pdf_y_costo_ciclo_vida` |
| CA-06.3 | El reporte incluye créditos de carbono y el avance a la meta de cero neto | `test_consigna.py::test_sostenibilidad_creditos_y_meta` |

## RF-07 Re-optimización dinámica ✔ / ◐

**Descripción.** Recalcular rutas ante pedidos nuevos, cancelaciones, accidentes o averías.

**Ampliación para Lima.** Además de tráfico, accidente, bloqueo de vía, clima, avería, pedido nuevo y cancelación, el
conductor puede reportar desde su celular **zona insegura**, neblina, tráfico, accidente o avería con un solo botón y su
ruta se recalcula sola (RES-09, RES-10). La re-optimización usa un límite de 10 s.

| CA | Criterio | Prueba |
|---|---|---|
| CA-07.1 | Ante un accidente, la ruta continúa desde la última entrega y conserva la trazabilidad (ruta origen e incidente) | E2E `rutas.spec.ts` |
| CA-07.2 | Ante una avería, las paradas pendientes pasan a vehículos libres | `test_api.py::test_averia_reparte_en_otro_vehiculo` |
| CA-07.3 | El conductor solo puede reportar sobre su propia ruta | `test_api.py::test_conductor_reporta_problema_y_su_ruta_se_reoptimiza` |
| CA-07.4 | La re-optimización de 100 pedidos con 14 vehículos tarda < 30 s | `scripts/prueba_carga.py` (9,2 s) |

**Limitación declarada.** La re-optimización usa el mismo servicio de RF-03: con la clave activa, la ruta nueva se
calcula con el tráfico de Google de ese momento. Como en RF-03, en la demostración no está activo y se usa el perfil
de hora punta. La lista de incidentes como tal (qué pasó y dónde) la registran el planificador y los conductores; SIMAT y
Waze CCP la ofrecen solo con convenio.

## RF-08 Gestión de conductores ✔

**Descripción.** Nombre, DNI, licencia y categoría, años de experiencia, disponibilidad y teléfono.

**Ampliación para Lima.** Jornada máxima de 8 horas con descanso obligatorio. Muchos conductores viven lejos (por
ejemplo, Villa El Salvador), así que cada conductor puede tener un **punto de partida** propio y su ruta sale desde ahí.
La categoría de licencia debe corresponder al vehículo (furgón A-IIb o superior, moto B-IIb o B-IIc).

| CA | Criterio | Prueba |
|---|---|---|
| CA-08.1 | DNI de 8 dígitos y único; teléfono celular de 9 dígitos | `test_api.py::test_conductor_licencia_segun_vehiculo_y_dni_unico`, `gestion.test.tsx` |
| CA-08.2 | Una licencia que no corresponde al vehículo se rechaza | `test_api.py::test_conductor_licencia_segun_vehiculo_y_dni_unico`, E2E `gestion.spec.ts` |
| CA-08.3 | La ruta del conductor con punto de partida sale de ese punto | `test_motor.py::test_cada_vehiculo_sale_de_su_punto_de_partida`, `test_consigna.py::test_conductor_con_punto_de_partida` |

## RF-09 Módulo de clientes ✔

**Descripción.** Preferencias de entrega: horario, puntos de referencia y restricciones de acceso.

**Ampliación para Lima.** Las bodegas abren de 6:00 a 21:00 con horarios variables; el horario del cliente se acepta entre
05:00 y 22:00 y se registran los días de atención. En los días que el cliente atiende, la ventana del pedido se recorta a su horario; los otros días se usa la ventana propia del pedido.

| CA | Criterio | Prueba |
|---|---|---|
| CA-09.1 | El horario del cliente debe estar entre 05:00 y 22:00 | `test_api.py::test_cliente_horario_fuera_de_rango`, `gestion.test.tsx` |
| CA-09.2 | El pedido hereda el horario del cliente y se ajusta a sus días de atención | `test_consigna.py::test_horario_del_cliente_restringe_la_ventana`, E2E `gestion.spec.ts` |
| CA-09.3 | Las restricciones de acceso se muestran al planificador y al conductor | `gestion.test.tsx` |

## RF-10 Plan de compensación de carbono ✔

**Descripción.** Calcular el CO₂ total y proponer un plan de compensación con proyectos locales.

**Ampliación para Lima.** El plan sugiere el programa "Árboles para Lima" de la Municipalidad, el Parque Zonal Huáscar y
la recuperación de las Lomas de Lima (Lachay, Villa María). Calcula los árboles necesarios por año (22 kg de CO₂
absorbidos por árbol al año) y el costo en bonos de carbono (S/ 60 por tonelada). El ADMIN registra las compensaciones
hechas y el sistema descuenta ese CO₂ del pendiente.

| CA | Criterio | Prueba |
|---|---|---|
| CA-10.1 | El plan muestra CO₂ pendiente, árboles por año y costo en bonos | `test_consigna.py::test_sostenibilidad_creditos_y_meta`, `paneles.test.tsx` |
| CA-10.2 | Una compensación registrada reduce el CO₂ neto | `test_consigna.py::test_sostenibilidad_creditos_y_meta` |

---

## Cobertura del MVP

| Requisitos | Implementados | Cobertura |
|---|:-:|:-:|
| RF-01 a RF-07 (mínimo del MVP) | 7 de 7 | 100 % |
| RF-08 a RF-10 (adicionales) | 3 de 3 | 100 % |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Requisitos funcionales adaptados a Lima Este con criterios de aceptación |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
