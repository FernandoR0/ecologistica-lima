[← Índice de documentación](../README.md)

# Casos de prueba

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión probada | 2.0.0 |
| Fecha | 15/12/2026 |

Cada caso indica la prueba automatizada que lo ejecuta. Rutas: `backend/tests/` (pytest), `frontend/src/test/`
(Vitest) y `frontend/e2e/` (Playwright).

---

## 1. Motor de optimización (RF-03 y restricciones de Lima)

| ID | Caso | Datos de entrada | Resultado esperado | Prueba |
|---|---|---|---|---|
| CP-01 | Capacidad en peso | Pedidos que suman más que la capacidad del vehículo | Ninguna ruta supera su capacidad | `test_motor.py::test_respeta_capacidad_en_peso` |
| CP-02 | Capacidad en volumen | Pedidos que superan el m³ del vehículo | Se reparten o quedan sin asignar | `test_respeta_capacidad_en_volumen` |
| CP-03 | Ventanas horarias | Pedidos con ventanas distintas | Llegadas dentro de su ventana | `test_respeta_ventanas_horarias` |
| CP-04 | Llegada tarde | Dos pedidos lejanos con la misma ventana corta | Uno llega tarde, marcado `fuera_ventana` | `test_llegada_tarde_se_permite_con_penalidad_y_se_marca` |
| CP-05 | Green VRP | Mismo recorrido, vehículo contaminante y uno limpio | Se usa el que emite menos | `test_green_vrp_prefiere_vehiculo_menos_contaminante` |
| CP-06 | Prioridad | Pedido EXPRESS y perecedero sin espacio para todos | Se atienden primero | `test_prioridad_express_y_perecedero_se_atienden_primero` |
| CP-07 | Descanso (RES-04) | Ruta de más de 4 h | Descanso de 60 min insertado | `test_descanso_de_una_hora_cada_cuatro_horas` |
| CP-08 | Jornada máxima (RES-04) | Conductor con jornada corta | No se supera | `test_jornada_maxima_del_conductor` |
| CP-09 | Centro Histórico | Pedido en el Centro, diésel antiguo y otro vehículo | Lo atiende el permitido | `test_zona_restringida_solo_vehiculos_permitidos` |
| CP-10 | Zona de riesgo (RES-10) | Tramo que cruza una zona de riesgo | El costo del tramo es mayor | `test_zona_de_riesgo_encarece_los_tramos` |
| CP-11 | Zona sensible (RES-03) | Zona sensible entre dos puntos con desvío posible | Se desvía | `test_zona_sensible_desvia_si_hay_alternativa` |
| CP-12 | Vía sin pavimentar (RES-12) | Pedido en zona sin pavimentar, vehículo pesado y uno liviano | Lo atiende el liviano | `test_via_sin_pavimentar_solo_vehiculos_livianos` |
| CP-13 | Reglas combinadas | Pedido en el Centro y otro sin pavimentar | Cada uno con un vehículo que cumple ambas reglas | `test_restriccion_de_centro_y_pavimento_se_combinan` |
| CP-14 | Neblina (RES-11) | Tramo por zona de neblina, en invierno y fuera de invierno, temprano y tarde | Más lento solo en invierno y entre 6:00 y 8:00 | `test_neblina_solo_en_invierno_y_temprano` |
| CP-15 | Pedido imposible | Pedido que no cabe en ningún vehículo | Queda sin asignar sin romper el plan | `test_descarta_pedido_imposible_sin_romper_plan` |
| CP-16 | Punto de partida | Conductores que salen desde su casa | Cada ruta empieza en su punto | `test_cada_vehiculo_sale_de_su_punto_de_partida` |
| CP-17 | Hora punta | Tramos en hora punta y fuera de ella | Congestión alta y fluida | `test_perfil_de_velocidad_y_congestion` |

## 2. API y reglas de negocio

| ID | Caso | Resultado esperado | Prueba |
|---|---|---|---|
| CP-18 | Registrar vehículo y placa duplicada (RF-01) | Se crea con su factor de emisión; la placa repetida se rechaza | `test_api.py::test_crud_vehiculo_factor_y_duplicado` |
| CP-19 | Validaciones del pedido (RF-02) | 422 con el campo que falló | `test_api.py::test_validaciones_de_pedido` |
| CP-20 | Pedido hereda datos del cliente | Dirección, ubicación y ventana del cliente | `test_api.py::test_pedido_hereda_datos_del_cliente` |
| CP-21 | Regla de placa (RES-04) | El vehículo restringido ese día no sale | `test_consigna.py::test_regla_de_placa_excluye_vehiculos_del_dia` |
| CP-22 | Flujo completo (RF-03, RF-05, RF-07) | Plan, incidente, nueva ruta e indicadores con ahorro | `test_api.py::test_flujo_optimizar_reoptimizar_indicadores` |
| CP-23 | Avería (RF-07) | Paradas pendientes pasan a otro vehículo | `test_api.py::test_averia_reparte_en_otro_vehiculo` |
| CP-24 | Pedido nuevo y cancelación (RF-07) | La ruta se recalcula con o sin el pedido | `test_consigna.py::test_reoptimizar_con_pedido_nuevo`, `test_reoptimizar_por_cancelacion` |
| CP-25 | Reporte del conductor (RES-09, RES-10) | 200 para el dueño de la ruta; 404 para otro usuario; incidente registrado | `test_api.py::test_conductor_reporta_problema_y_su_ruta_se_reoptimiza` |
| CP-26 | Conductor ve solo su ruta (RES-08) | No puede marcar paradas ajenas | `test_api.py::test_conductor_ve_y_marca_solo_su_ruta` |
| CP-27 | Zonas (RES-09) | Solo el ADMIN crea y elimina | `test_consigna.py::test_zonas_solo_admin_crea_y_elimina` |
| CP-28 | PDF y ciclo de vida (RF-06, RES-01) | PDF válido; costos por vehículo | `test_consigna.py::test_reporte_pdf_y_costo_ciclo_vida` |
| CP-29 | Créditos y meta cero neto (RF-06, RES-02) | Créditos y porcentaje de avance | `test_consigna.py::test_sostenibilidad_creditos_y_meta` |

## 3. Seguridad (RNF-02)

| ID | Caso | Resultado esperado | Prueba |
|---|---|---|---|
| CP-30 | Login correcto e incorrecto | 200 con token; 401 | `test_auth.py::test_login_correcto_devuelve_token`, `test_login_incorrecto_401` |
| CP-31 | Bloqueo tras 3 intentos | Cuenta bloqueada y registro en la bitácora | `test_auth.py::test_bloqueo_tras_tres_intentos_y_auditoria` |
| CP-32 | Sin token o token alterado | 401 | `test_endpoint_protegido_sin_token`, `test_token_invalido` |
| CP-33 | Roles | Conductor no crea vehículos; auditor solo lee; planificador no administra | `test_conductor_no_puede_crear_vehiculos`, `test_auditor_solo_lectura`, `test_planificador_no_entra_a_administracion` |
| CP-34 | Cabeceras de seguridad | `X-Frame-Options: DENY` contra clickjacking | `test_auth.py::test_me_y_cabeceras_seguridad` |
| CP-35 | Auditoría | Las operaciones se registran y se exportan a CSV | `test_consigna.py::test_auditoria_registra_y_exporta_csv` |

## 4. Interfaz y extremo a extremo

| ID | Caso | Resultado esperado | Prueba |
|---|---|---|---|
| CP-36 | Generar rutas y verlas en el mapa (RF-03, RF-04) | Resumen FACTIBLE, pines, leyenda y congestión por tramo | E2E `rutas.spec.ts` |
| CP-37 | Incidente desde la pantalla Rutas (RF-07) | Ruta nueva con su origen | E2E `rutas.spec.ts` |
| CP-38 | Conductor marca la entrega | Confirmación de entrega con la hora | E2E `rutas.spec.ts` |
| CP-39 | Conductor reporta un problema | Confirmación, envío y aviso "Avisamos al planificador y recalculamos tu ruta" | `rutas.test.tsx` |
| CP-40 | Sin señal (RNF-06) | La app abre, guarda la entrega y la envía al volver la red | E2E `rutas.spec.ts` |
| CP-41 | Dibujar una zona | 3 puntos, nombre y tipo; aparece en la lista | `consigna.test.tsx` |
| CP-42 | Auditor ve zonas sin formulario | Lista visible, sin botones de edición | `sprint4.test.tsx` |
| CP-43 | Descargar PDF (RF-06) | Se descarga `reporte-sostenibilidad-….pdf` | E2E `rutas.spec.ts` |
| CP-44 | Accesibilidad (RNF-03) | 0 violaciones graves de axe en acceso, pantallas internas y formulario con mapa | E2E `accesibilidad.spec.ts` |
| CP-45 | Celular | Menú con botón y sin desplazamiento horizontal | E2E `auth.spec.ts` |
| CP-46 | Errores del servidor | Mensajes comprensibles ante 503, red caída o API lenta | E2E `disponibilidad.spec.ts` |

## 5. Rendimiento (RNF-01)

| ID | Caso | Meta | Prueba |
|---|---|---|---|
| CP-47 | Planificar 150 pedidos con 15 vehículos | ≤ 45 s | `scripts/prueba_carga.py` |
| CP-48 | Re-optimizar 100 pedidos con 14 vehículos | < 30 s | `scripts/prueba_carga.py` |
| CP-49 | Listados de la API | < 500 ms | E2E `rendimiento.spec.ts` |
| CP-50 | Pantalla de acceso | TTFB, FCP y LCP dentro del presupuesto | E2E `rendimiento.spec.ts` |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | 50 casos de prueba trazados a pruebas automatizadas |

[← Índice de documentación](../README.md)
