[← Índice de documentación](../README.md)

# Plan de pruebas

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión probada | 2.0.0 |
| Responsable | Fernando Rodrigo Chaupis Espinoza |
| Fecha | 15/12/2026 |

---

## 1. Objetivo

Comprobar que el MVP cumple RF-01 a RF-10, RNF-01 a RNF-07 y las restricciones RES-01 a RES-12 en el contexto de Lima
Este, con evidencia reproducible.

## 2. Alcance

| Incluido | Excluido |
|---|---|
| Motor de optimización, API, interfaz web, modo conductor, reportes, seguridad, accesibilidad, rendimiento | Integración con Waze o SIMAT (requieren convenio), llamadas reales a Google en las pruebas automáticas (se simulan sus respuestas), pruebas de campo con conductores reales, carga de 1 000 pedidos en una sola instancia |

## 3. Niveles y herramientas

| Nivel | Qué se prueba | Herramienta | Cantidad |
|---|---|---|--:|
| Unitarias del motor | Restricciones del VRPTW y reglas de Lima sin base de datos | pytest (`tests/test_motor.py`) | 26 |
| Integración de la API | Endpoints con base SQLite en memoria, roles, validaciones, flujos de re-optimización | pytest + TestClient | 55 |
| Componentes de la interfaz | Pantallas, formularios, mapa, modo conductor, sin conexión | Vitest + Testing Library | 108 |
| Extremo a extremo | Flujos completos en el navegador con la API real y los datos de Lima | Playwright (Chromium, Firefox, WebKit) | 28 por navegador |
| Accesibilidad | WCAG 2.1 AA en las pantallas | axe-core dentro de Playwright | 3 |
| Rendimiento | 150 pedidos / 15 vehículos y re-optimización | `scripts/prueba_carga.py` | 2 escenarios × 5 repeticiones |
| Aceptación | Criterios CA de cada RF ejecutados como usuario | Guion manual + E2E | 10 RF |

## 4. Entorno

| Elemento | Valor |
|---|---|
| Equipo | Laptop Windows 11, Python 3.12, Node.js 22 |
| Base de datos | SQLite (pruebas) con el mismo modelo que PostgreSQL |
| Datos | Seed de Lima (4 distritos, 6 zonas, 10 clientes, 5 vehículos, 20 pedidos) y datos generados en las pruebas |
| Navegadores | Chromium, Firefox y WebKit de Playwright; celular emulado de 390 × 844 |

## 5. Criterios de entrada y salida

| Criterio | Condición |
|---|---|
| Entrada | El código compila (`tsc -b`), pasa lint (Ruff y ESLint) y el seed carga sin errores |
| Salida | 100 % de pruebas automáticas aprobadas, cobertura ≥ 80 %, planificación ≤ 45 s, re-optimización < 30 s, 0 violaciones graves de accesibilidad |
| Suspensión | Un error que impida generar rutas o iniciar sesión |

## 6. Riesgos de las pruebas

| Riesgo | Mitigación |
|---|---|
| Pruebas que dependen de la hora real (jornada, hora punta) | La hora se fija en la prueba (`monkeypatch`) |
| El motor es estocástico en el orden de las paradas | Se verifican propiedades (capacidad, ventanas, zonas), no un orden exacto |
| Servicios externos (mapas, geocodificación) | La geocodificación se simula en Vitest y en E2E (respuesta fija de Nominatim); los mosaicos del mapa se cargan reales |
| Suspensión del equipo durante pruebas largas | Se repite la prueba afectada y se registra |

## 7. Cronograma

| Actividad | Fecha |
|---|---|
| Pruebas unitarias e integración | 15/12/2026 |
| Pruebas de interfaz y E2E | 15/12/2026 |
| Pruebas de rendimiento | 15/12/2026 |
| Aceptación | 15/12/2026 |

## 8. Entregables

- [Casos de prueba](02%20Casos%20de%20prueba.md)
- [Resultados de aceptación](03%20Resultados%20de%20aceptacion.md)
- [Resultados de rendimiento](04%20Resultados%20de%20rendimiento.md)
- Evidencias en [evidencias/](evidencias/)

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Plan de pruebas de la versión de Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
