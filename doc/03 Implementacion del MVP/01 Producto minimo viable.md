[← Índice de documentación](../README.md)

# Implementación del producto mínimo viable (MVP)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión del MVP | 2.0.0 |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Fecha | 15/12/2026 |

---

## 1. Alcance y cobertura

La consigna pide implementar al menos el 70 % de RF-01 a RF-07. El MVP cubre **7 de 7 (100 %)** y además RF-08 a RF-10.

| RF | Funcionalidad | Estado | Dónde está | Prueba principal |
|---|---|:-:|---|---|
| RF-01 | Gestión de flota | ✔ | Pantalla Flota · `routers/gestion.py` | `test_api.py::test_crud_vehiculo_factor_y_duplicado` |
| RF-02 | Gestión de pedidos con ventana, peso, volumen y prioridad | ✔ | Pantalla Pedidos · `routers/gestion.py` | `test_api.py::test_validaciones_de_pedido` |
| RF-03 | Rutas optimizadas (VRPTW + Green VRP, Búsqueda Tabú) | ✔ | Pantalla Rutas · `optimization/vrptw.py` | `test_motor.py` (26 pruebas) |
| RF-04 | Rutas en el mapa con congestión por tramo | ✔ | `components/MapaRutas.tsx` | `rutas.test.tsx`, E2E `rutas.spec.ts` |
| RF-05 | Dashboard de indicadores | ✔ | `pages/Paneles.tsx` · `services/indicadores.py` | `test_consigna.py::test_dashboard_vacio_y_con_rutas` |
| RF-06 | Reporte de sostenibilidad en PDF con costo del ciclo de vida | ✔ | `services/reporte_pdf.py` | `test_consigna.py::test_reporte_pdf_y_costo_ciclo_vida` |
| RF-07 | Re-optimización dinámica (planificador y conductor) | ✔ | Pantallas Rutas y Mi ruta · `services/planificacion.py` | `test_api.py::test_conductor_reporta_problema_y_su_ruta_se_reoptimiza` |
| RF-08 | Conductores y modo conductor | ✔ | Pantallas Conductores y Mi ruta | `test_api.py::test_conductor_ve_y_marca_solo_su_ruta` |
| RF-09 | Clientes con horario y referencia | ✔ | Pantalla Clientes | `test_consigna.py::test_horario_del_cliente_restringe_la_ventana` |
| RF-10 | Plan de compensación de carbono | ✔ | Pantalla Sostenibilidad | `test_consigna.py::test_sostenibilidad_creditos_y_meta` |

El detalle de los criterios de aceptación está en [Requerimientos funcionales](../01%20Analisis%20de%20requerimientos/02%20Requerimientos%20funcionales.md).

## 2. Reutilización y cambios para Lima

El MVP parte de la versión de EcoLogística hecha en el curso (Huancayo) y se adaptó al caso de Lima Este:

| Área | Reutilizado | Nuevo o adaptado para Lima |
|---|---|---|
| Motor | VRPTW + Green VRP, Búsqueda Tabú, ventanas, capacidad, jornada, descansos, hora punta, Centro restringido, zonas de riesgo | Vías sin pavimentar (RES-12), zonas sensibles (RES-03), neblina de junio a setiembre (RES-11), combinación de reglas por pedido |
| Datos | Modelo de tablas | Depósito en SJL, límites de los 4 distritos (OSM), 6 zonas, 10 clientes, 5 vehículos (incluye GNV y eléctrico), regla de placa de Lima |
| Validación | Rango de coordenadas y distritos | Rango de Lima Este y distritos SJL, El Agustino, Santa Anita y Ate |
| Conductor | Modo conductor, foto, sin conexión | **Reportar un problema** con un botón (tráfico, accidente, vía cerrada, neblina, zona insegura, avería) |
| Administración | Usuarios, parámetros, bitácora | **Dibujar zonas en el mapa** (carga manual de RES-09) |
| Indicadores | Dashboard, PDF, ciclo de vida | Precio del GNV por m³, compensación con proyectos de Lima |
| Análisis | — | `scripts/roi_gnv.py` (ROI del GNV a 3 años) |

## 3. Demostración con los datos de Lima

```bash
cd backend
python -m app.seed
uvicorn app.main:app --reload
cd ../frontend && npm run dev
```

Ingresar como `planificador@ecologistica.pe` / `Plan123*`, ir a **Rutas** y pulsar **Generar rutas optimizadas**.

Resultado medido el martes 15/12/2026 (regla de placa: no salen las terminadas en 3 o 4, así que BXA-204 queda fuera),
con el límite del motor en 30 s:

| Indicador | Ruta secuencial | Ruta optimizada | Diferencia |
|---|--:|--:|--:|
| Pedidos | 20 | 20 asignados | 0 sin asignar |
| Vehículos usados | — | 4 | — |
| Distancia | 74,00 km | 57,22 km | **-22,7 %** |
| CO₂ | 16,85 kg | 12,05 kg | **-28,5 %** |
| Tiempo de cálculo | — | 21,0 s | ≤ 45 s |

Los pedidos de "Bodega Los Cerros", ubicada en la zona sin pavimentar de las laderas de SJL, los atiende el vehículo
eléctrico EXA-305 (600 kg). Las camionetas de 1 500 y 1 200 kg no entran a esa zona.

Las capturas de cada pantalla están en [Prototipos de interfaz](../02%20Diseno%20de%20la%20solucion/04%20Prototipos%20de%20interfaz.md).

## 4. Limitaciones conocidas

| Limitación | Motivo | Mitigación en el MVP | Siguiente paso |
|---|---|---|---|
| Tráfico en tiempo real sin activar | Google exige un perfil de facturación con prepago; Waze CCP y SIMAT requieren convenio | Perfil de hora punta + reportes de conductores y planificador | Poner la clave de Google en `GOOGLE_MAPS_API_KEY` (código ya listo) |
| La optimización usa distancias en línea recta × factor vial | Una matriz de 150 × 150 por calles exige un servidor de rutas propio | Factor 1,3 ajustable. El mapa sí dibuja cada ruta por las calles con OSRM y sugiere alternas más seguras (RES-10) | OSRM propio con la red vial de Lima para la matriz de distancias |
| El trazado por calles usa el servidor público de OSRM | Servicio de demostración con límite de uso | Si no responde, el mapa dibuja líneas rectas y lo avisa por tramo | OSRM propio (`OSRM_URL`) |
| Zonas cargadas a mano | No hay fuente abierta de calles sin pavimentar ni de delitos por cuadra | El ADMIN las dibuja; datos de la PNP y de los conductores | Importar capas de la Municipalidad o del INEI si se publican |
| 1 000 pedidos no se resuelven en una sola instancia en 45 s | Tamaño del problema | Probado hasta 150 pedidos / 15 vehículos | Partición por distrito (ver [Arquitectura](../02%20Diseno%20de%20la%20solucion/01%20Arquitectura.md)) |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Alcance, reutilización y demostración del MVP para Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
