[← Índice de documentación](../README.md)

# Restricciones del proyecto (RES-01 a RES-12)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

Para cada restricción: qué pide el caso, cómo se adapta a Lima Este, cómo se cumple y cómo se verifica.

---

| Código | Restricción y adaptación a Lima | Cómo se cumple | Verificación |
|---|---|---|---|
| **RES-01** Costo del ciclo de vida | TCO con adquisición, diésel S/ 17,50/gal, mantenimiento S/ 1,20/km, SOAT + seguro, depreciación 20 % anual y sueldos de S/ 1 500. Evaluar GNV (S/ 12,50/m³, conversión S/ 5 000 por vehículo) a 3 años | Reporte de costo del ciclo de vida por vehículo (combustible según su tipo, mantenimiento, depreciación, seguros y sueldo del conductor de S/ 1 500 al mes prorrateado por día). Análisis del ROI de GNV con `backend/scripts/roi_gnv.py` | `test_consigna.py::test_reporte_pdf_y_costo_ciclo_vida`; [Factibilidad](06%20Analisis%20de%20factibilidad.md) |
| **RES-02** Cero carbono neto en 3 años | Optimización de rutas + migración de flota + compensación con "Árboles para Lima", Parque Zonal Huáscar o Lomas de Lima | Indicador de avance a cero neto, plan de compensación con árboles por año y bonos, registro de compensaciones hechas | `test_consigna.py::test_sostenibilidad_creditos_y_meta` |
| **RES-03** Ambientales | Evitar reservas ecológicas y reducir ruido en zonas residenciales; mapa de colegios, hospitales y parques zonales | Zonas `SENSIBLE`: los tramos que las cruzan cuestan 1,2 veces más, así el motor las rodea si hay alternativa. Pantanos de Villa y Lomas de Lachay quedan fuera del área de reparto | `test_motor.py::test_zona_sensible_desvia_si_hay_alternativa` |
| **RES-04** Sociales | 8 h de conducción como máximo, 1 h de descanso cada 4 h; placa (D.S. N.º 033-2012-MTC) y Centro Histórico | Jornada de 480 min, descanso de 60 min al superar 240 min; regla de placa por día; zona restringida del Centro | `test_motor.py::test_descanso_de_una_hora_cada_cuatro_horas`, `test_consigna.py::test_regla_de_placa_excluye_vehiculos_del_dia` |
| **RES-05** Económicas | MVP de S/ 500 000 y S/ 120 000 anuales de operación; desarrolladores a S/ 25-50/h; nube en dólares (USD 500/mes) | Presupuesto del MVP dentro del tope y estructura de costos operativos | [Factibilidad](06%20Analisis%20de%20factibilidad.md) |
| **RES-06** Tecnológicas | Código abierto (FastAPI, React, PostgreSQL, Leaflet/OSM); SJL con poca fibra: responsive y usable con 2G/3G | FastAPI + React + PostgreSQL + Leaflet/OSM + OR-Tools. Respuestas comprimidas (GZip), ETag, paginación, polígonos simplificados y modo sin conexión | `test_api.py::test_gzip_y_etag`, E2E `rendimiento.spec.ts` |
| **RES-07** Culturales | Español peruano ("vamos a la ruta", "jato", "chamba"), conductores con educación básica, iconos universales y colores de advertencia | Mensajes cortos y en segunda persona: "¡Vamos a la ruta! Hoy tu chamba son N entregas", "Ahora vas a…", "Se malogró el carro", "¡Buena chamba! Deja el carro en el depósito y de ahí a tu jato", "Has ahorrado S/ …". Iconos universales: ✉ entrega pendiente, 🚚 vehículo, 🚦 tráfico, 📍 dirección, ✔ completado, 📷 foto. Rojo para urgencia y verde para completado | `rutas.test.tsx` (modo conductor); [Prototipos](../02%20Diseno%20de%20la%20solucion/04%20Prototipos%20de%20interfaz.md) |
| **RES-08** Normativas | Ley N.º 29733, Ley de Tránsito y normas del MTC; sin datos sensibles del conductor y acceso solo a su ruta | Sin datos médicos; roles; el conductor solo ve y reporta su ruta; licencia acorde al vehículo | `test_api.py::test_conductor_ve_y_marca_solo_su_ruta`, `test_api.py::test_conductor_reporta_problema_y_su_ruta_se_reoptimiza` |
| **RES-09** Datos | Datos georreferenciados de Lima y tráfico en tiempo real con precisión variable; permitir carga manual (reportes de conductores) | Coordenadas validadas en Lima Este, geocodificación limitada al área, distritos de OSM. Integración con Google Routes API lista pero sin activar en la demostración (requiere facturación con prepago); se usa el perfil de hora punta. Carga manual: incidentes del planificador y reportes del conductor con un botón; zonas dibujadas por el ADMIN | `test_api.py::test_conductor_reporta_problema_y_su_ruta_se_reoptimiza`, `test_trafico.py`, `consigna.test.tsx` (zonas) |
| **RES-10** Seguridad vial | Evitar Ciudad Satélite de Santa Anita, cerros de SJL y puntos de accidentes; datos de la PNP y reportes de conductores | Zonas `RIESGO` (costo × 1,5 en el motor); en el mapa, si un tramo por calles cruza una zona de riesgo se sugiere la ruta alterna más segura (OSRM) o se avisa; el conductor reporta "zona insegura" y su ruta se recalcula; el ADMIN registra zonas con datos de la PNP | `test_motor.py::test_zona_de_riesgo_encarece_los_tramos`, `test_trazado.py`, `rutas.test.tsx` |
| **RES-11** Climáticas | Neblina de junio a setiembre, baja visibilidad de 6:00 a 8:00 | Zonas `NEBLINA`: en invierno el tramo cuesta 1,3 veces más y entre 6:00 y 8:00 se recorre un 25 % más lento | `test_motor.py::test_neblina_solo_en_invierno_y_temprano` |
| **RES-12** Infraestructura | Calles sin pavimentar en cerros de SJL; clasificar vías y evitar vehículos pesados en calles de tierra | Zonas `NO_PAVIMENTADA` dibujadas en *Administración → Zonas del mapa*; solo vehículos de hasta 1 000 kg atienden esos pedidos | `test_motor.py::test_via_sin_pavimentar_solo_vehiculos_livianos`, `test_restriccion_de_centro_y_pavimento_se_combinan` |

## Supuestos y valores elegidos

| Parámetro | Valor | Motivo |
|---|---|---|
| Vehículo "pesado" para RES-12 | Capacidad > 1 000 kg | Las camionetas de 1 500 kg del caso son las de mayor carga por eje; las de 600-1 000 kg y las motos pasan por calles angostas |
| Multiplicador de riesgo | 1,5 | El motor solo acepta la zona si el desvío cuesta más de 50 % extra |
| Multiplicador de zona sensible | 1,2 | Menor que el de riesgo: es preferible rodear, no prohibir |
| Multiplicador de neblina (jun-set) | 1,3 y 25 % más de tiempo de 6:00 a 8:00 | Refleja menor velocidad por baja visibilidad |

Estos valores son supuestos de diseño que se deben calibrar con datos reales de la operación.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Restricciones RES-01 a RES-12 adaptadas a Lima Este |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
