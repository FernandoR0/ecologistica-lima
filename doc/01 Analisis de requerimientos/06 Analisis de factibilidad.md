[← Índice de documentación](../README.md)

# Análisis de factibilidad

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |
| Tipo de cambio de referencia | S/ 3,70 por USD (el caso equipara S/ 500 000 a ≈ USD 135 000) |

---

## 1. Factibilidad técnica

| Aspecto | Evaluación | Resultado |
|---|---|---|
| Metaheurística | Búsqueda Tabú de Google OR-Tools (código abierto, Apache 2.0) sobre VRPTW + Green VRP | Factible: 150 pedidos / 15 vehículos en 29,4 s (meta 45 s) |
| Stack | FastAPI, React, PostgreSQL, Leaflet/OpenStreetMap: todos de código abierto, como pide RES-06 | Factible, sin licencias |
| Datos geográficos | Límites distritales de OpenStreetMap; geocodificación con Nominatim limitada a Lima Este | Factible; para producción conviene un Nominatim propio por el límite de uso del servicio público |
| Tráfico en tiempo real | Waze for Cities y SIMAT exigen convenio con una entidad pública; Google Maps Routes API se paga por consulta con un cupo mensual gratuito | Parcial: la integración con Google Routes API está implementada (una consulta por ruta) pero sin activar, porque requiere un perfil de facturación con prepago. El MVP usa el perfil de hora punta y reportes manuales (RES-09) |
| Conectividad en SJL | Modo sin conexión con *service worker* y envío diferido | Factible y probado (E2E) |
| Equipo | Un desarrollador construyó el MVP; un equipo de 7-9 personas puede llevarlo a producción en 6 meses | Factible |
| Riesgos técnicos | Escalar a 1 000 pedidos (partición por distrito), calidad de coordenadas en zonas sin nomenclatura | Mitigados en el diseño; requieren validación en campo |

## 2. Presupuesto del MVP (tope S/ 500 000, RES-05)

Estimación para que un equipo profesional lleve el MVP a producción en **6 meses** (26 semanas; 1 040 h a tiempo
completo). Tarifas dentro del rango del caso (S/ 25 a S/ 50 por hora).

| Rubro | Detalle | Cálculo | Monto (S/) |
|---|---|---|--:|
| Jefe de proyecto | Tiempo completo | 1 040 h × S/ 50 | 52 000 |
| Arquitecto de software | Medio tiempo | 520 h × S/ 50 | 26 000 |
| Desarrolladores backend y optimización | 2 a tiempo completo | 2 × 1 040 h × S/ 45 | 93 600 |
| Desarrolladores frontend | 2 a tiempo completo | 2 × 1 040 h × S/ 35 | 72 800 |
| QA | Tiempo completo | 1 040 h × S/ 30 | 31 200 |
| Diseñador UX/UI | Medio tiempo | 520 h × S/ 35 | 18 200 |
| DevOps | Medio tiempo | 520 h × S/ 45 | 23 400 |
| **Subtotal personal** | | | **317 200** |
| Nube durante el desarrollo | USD 500 al mes (caso) | 6 × 500 × 3,70 | 11 100 |
| Celulares de prueba de gama baja | Para validar el modo conductor | 5 × S/ 600 (estimado) | 3 000 |
| Pruebas de campo y capacitación de conductores | Recorridos piloto en SJL, Santa Anita y Ate | Estimado | 15 000 |
| Licencias | FastAPI, React, PostgreSQL, OR-Tools, Leaflet | Código abierto | 0 |
| **Subtotal** | | | **346 300** |
| Contingencia (15 %) | Riesgos técnicos y de datos | 346 300 × 0,15 | 51 945 |
| **Total estimado** | | | **398 245** |
| Reserva de gestión | Consumo de Google Routes API por encima del cupo gratuito e integración con Waze for Cities o SIMAT si se firma convenio (fase 2) | 500 000 − 398 245 | 101 755 |
| **Tope del caso** | | | **500 000** |

## 3. Costo operativo anual (S/ 120 000, RES-05)

| Rubro | Cálculo | Monto anual (S/) |
|---|---|--:|
| Servidores en la nube | 12 × USD 500 × 3,70 | 22 200 |
| Soporte técnico | 1 040 h × S/ 40 | 41 600 |
| Mantenimiento evolutivo | 600 h × S/ 45 | 27 000 |
| Dominio, correo y monitoreo | Estimado | 3 000 |
| Capacitación continua de conductores | Estimado | 6 000 |
| Reserva | Diferencia hasta el tope | 20 200 |
| **Total** | | **120 000** |

## 4. Beneficio económico del sistema

**Kilómetros de la flota.** El caso da 3,5 t de CO₂ al mes. Con el factor del diésel que usa el motor (2,68 kg/L) y el
rendimiento de la camioneta diésel del seed (9 km/L), la flota recorre:

`3 500 kg ÷ (2,68 ÷ 9) kg/km = 11 753,7 km al mes ≈ 783,6 km por vehículo` → **141 044 km al año**.

**Costo por km.** Diésel: S/ 17,50 ÷ 3,785 L ÷ 9 km/L = S/ 0,5137/km. Mantenimiento: S/ 1,20/km. Total
**S/ 1,7137/km** → **S/ 241 709 al año** en combustible y mantenimiento.

**Reducción de kilómetros.** En la planificación de los 20 pedidos del seed de Lima, la ruta optimizada recorrió
57,22 km frente a 74,00 km de la ruta secuencial (**-22,7 %** en km y -28,5 % en CO₂). Como esa línea base es pesimista,
se evalúan tres escenarios:

| Escenario | Reducción de km | Ahorro anual (S/) | CO₂ evitado (t/año) |
|---|:-:|--:|--:|
| Conservador | 10 % | 24 171 | 4,2 |
| Medio | 20 % | 48 342 | 8,4 |
| Medido en el seed | 22,7 % | 54 868 | 9,5 |

**Conclusión económica.** Para recuperar en 3 años la inversión (S/ 500 000) y pagar la operación (S/ 120 000 al año),
el sistema debe ahorrar ≈ S/ 286 667 al año. Con la flota actual de 15 camionetas, el ahorro de combustible y
mantenimiento no alcanza en ningún escenario. Con la flota proyectada de 50 vehículos (RNF-04) el costo anual por km
sube a ≈ S/ 805 696 y el punto de equilibrio exige reducir 35,6 % de los km. Por eso:

1. El proyecto se justifica si suma los beneficios que el caso menciona pero no cuantifica: menos penalidades por el
   22 % de entregas fuera de horario y menos pérdida de clientes.
2. Conviene invertir por fases: el MVP de este repositorio demuestra que el núcleo puede construirse con mucho menos
   (la versión académica costó USD 4 484, ≈ S/ 16 593), y la inversión mayor se reserva para escalar.

## 5. ROI de migrar la flota a GNV en 3 años (RES-01)

Cálculo reproducible con `python -m scripts.roi_gnv` (carpeta `backend`). Datos del caso: 15 vehículos, diésel
S/ 17,50/gal, GNV S/ 12,50/m³, conversión S/ 5 000 por vehículo → **inversión S/ 75 000**. El rendimiento en GNV
(km/m³) no lo da el caso: se evalúan 7,5 km/m³ (conservador) y 12 km/m³ (favorable), a validar con el taller de
conversión.

Fórmulas: `ahorro anual = (costo/km diésel − costo/km GNV) × 141 044 km` · `ROI = (ahorro × 3 − inversión) ÷ inversión`
· `precio de equilibrio = rendimiento × (costo/km diésel − inversión ÷ (3 × km anuales))`.

| Rendimiento GNV | Precio GNV (S/ por m³) | Costo/km GNV | Ahorro anual flota (S/) | Beneficio neto 3 años (S/) | ROI 3 años | Recuperación |
|---|:-:|:-:|--:|--:|--:|:-:|
| 7,5 km/m³ | **12,50 (caso)** | 1,6667 | −162 617 | −562 850 | −750,5 % | No se recupera |
| 7,5 km/m³ | 4,00 | 0,5333 | −2 766 | −83 297 | −111,1 % | No se recupera |
| 7,5 km/m³ | 2,00 | 0,2667 | 34 846 | 29 538 | 39,4 % | 2,15 años |
| 12 km/m³ | **12,50 (caso)** | 1,0417 | −74 464 | −298 391 | −397,9 % | No se recupera |
| 12 km/m³ | 4,00 | 0,3333 | 25 443 | 1 329 | 1,8 % | 2,95 años |
| 12 km/m³ | 2,00 | 0,1667 | 48 951 | 71 852 | 95,8 % | 1,53 años |

Costo por km en diésel: S/ 0,5137.

**Interpretación.**

- Con el precio que indica el caso (S/ 12,50 por m³), **el GNV cuesta más por km que el diésel** y la conversión no se
  recupera en 3 años: el ROI es negativo en ambos rendimientos.
- La migración conviene si el precio del GNV está por debajo del **precio de equilibrio**: S/ 2,52 por m³ con
  7,5 km/m³ o S/ 4,04 por m³ con 12 km/m³. Antes de decidir se debe confirmar el precio vigente en los grifos de Lima.
- En emisiones, el GNV sí ayuda: evita entre 5,7 y 19,3 t de CO₂ al año, lo que acerca la meta de cero neto de RES-02.
- Riesgo técnico: los motores diésel no se convierten a GNV de la misma forma que los de gasolina (requieren sistemas
  duales o cambio de motor). Hay que validarlo con un taller certificado antes de presupuestar.

**Recomendación.** Mantener el diésel mientras el precio del GNV supere el precio de equilibrio. Priorizar la
optimización de rutas (ahorro sin inversión en flota) y, en las renovaciones de flota, comparar GNV y eléctrico con el
mismo cálculo del ciclo de vida.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Factibilidad técnica y económica, presupuesto del MVP y ROI del GNV a 3 años |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
