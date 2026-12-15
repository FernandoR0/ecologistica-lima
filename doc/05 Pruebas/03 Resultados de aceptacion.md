[← Índice de documentación](../README.md)

# Resultados de pruebas y aceptación

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión probada | 2.0.0 |
| Fecha de ejecución | 15/12/2026 |
| Ejecutado por | Fernando Rodrigo Chaupis Espinoza |

---

## 1. Resumen de la ejecución automática

| Suite | Comando | Resultado | Cobertura | Evidencia |
|---|---|:-:|:-:|---|
| Backend (pytest) | `cd backend && pytest --cov=app` | **99 / 99** ✔ | 95 % de líneas | [backend-pytest-cobertura.txt](evidencias/backend-pytest-cobertura.txt), [junit](evidencias/backend-pytest-junit.xml) |
| Frontend (Vitest) | `cd frontend && npx vitest run --coverage` | **108 / 108** ✔ | 98,71 % de líneas | [frontend-vitest-cobertura.txt](evidencias/frontend-vitest-cobertura.txt) |
| Extremo a extremo (Playwright, Chromium) | `npx playwright test --project=chromium` | **28 / 28** ✔ en 1,4 min | — | [e2e-playwright-chromium.txt](evidencias/e2e-playwright-chromium.txt) |
| Rendimiento | `python -m scripts.prueba_carga 30 5` | 2 / 2 escenarios ✔ | — | [rendimiento-prueba-carga.txt](evidencias/rendimiento-prueba-carga.txt) |
| Lint | `ruff check .` · `npm run lint` · `tsc -b` | Sin errores | — | — |

**Incidencias durante la ejecución**

| Incidencia | Causa | Acción |
|---|---|---|
| Una primera corrida E2E tuvo 3 fallos | Dos por suspensión del equipo (`ERR_NETWORK_IO_SUSPENDED`) y uno por una expectativa del texto de coordenadas que no se había adaptado a Lima | Se corrigió la expectativa y se repitió la suite completa: 28/28 |
| `test_conductor_reporta_problema_y_su_ruta_se_reoptimiza` falló al correr de noche | La prueba usaba la hora real de Lima y, pasada la jornada, no quedaba tiempo para recalcular | Se fija la hora a las 10:00 dentro de la prueba; pasa a cualquier hora |

## 2. Aceptación por requerimiento funcional

Criterio: un RF se acepta si todos sus criterios de aceptación (CA) pasan.

| RF | Criterios | Aprobados | Estado | Observación |
|---|--:|--:|:-:|---|
| RF-01 Gestión de flota | 4 | 4 | Aceptado | — |
| RF-02 Gestión de pedidos | 5 | 5 | Aceptado | — |
| RF-03 Rutas optimizadas | 11 | 11 | Aceptado con limitación | Integración con Google Routes API probada con respuestas simuladas; sin activar en la demo (requiere facturación con prepago) |
| RF-04 Rutas en el mapa | 4 | 4 | Aceptado | — |
| RF-05 Dashboard | 3 | 3 | Aceptado | — |
| RF-06 Reporte de sostenibilidad | 3 | 3 | Aceptado | — |
| RF-07 Re-optimización | 4 | 4 | Aceptado con limitación | Incidentes registrados por planificador y conductor; tráfico de Google sin activar y SIMAT requiere convenio |
| RF-08 Conductores | 3 | 3 | Aceptado | Adicional |
| RF-09 Clientes | 3 | 3 | Aceptado | Adicional |
| RF-10 Compensación | 2 | 2 | Aceptado | Adicional |
| **Total** | **42** | **42** | | |

Los criterios de cada RF y la prueba que los verifica están en
[Requerimientos funcionales](../01%20Analisis%20de%20requerimientos/02%20Requerimientos%20funcionales.md).

## 3. Aceptación por requerimiento no funcional

| RNF | Meta | Resultado | Estado |
|---|---|---|:-:|
| RNF-01 Rendimiento | ≤ 45 s (150/15); < 30 s re-optimización | 29,4 s máx.; 9,2 s | ✔ |
| RNF-02 Seguridad | OWASP Top 10, Ley N.º 29733 | Roles, bcrypt, JWT, bloqueo, bitácora, validación; pruebas CP-30 a CP-35 | ✔ |
| RNF-03 Accesibilidad | WCAG 2.1 AA | 0 violaciones graves de axe en 3 pruebas E2E | ✔ |
| RNF-04 Escalabilidad | 1 000 pedidos, 50 vehículos | Diseño con réplicas y partición por distrito; probado el tamaño de cada partición | ◐ Diseño |
| RNF-05 Usabilidad | Modo conductor simple | Modo conductor con botones grandes; SUS 84,5 en la versión base | ✔ |
| RNF-06 Disponibilidad | 99,5 % de 5:00 a 22:00 | Modo sin conexión probado; 10/10 sondeos; la medición del 99,5 % requiere producción | ◐ Parcial |
| RNF-07 Documentación | Manuales, Swagger, código | Carpeta `/doc` completa | ✔ |

## 4. Escenarios de aceptación con los datos de Lima

Con el seed de Lima el martes 15/12/2026:

| # | Escenario | Pasos | Resultado | Verificado con | Estado |
|--:|---|---|---|---|:-:|
| 1 | Plan del día | Planificador → Rutas → Generar | FACTIBLE, 20 pedidos asignados, ninguno pendiente | Corrida del seed y captura `04-rutas-mapa.png` | ✔ |
| 2 | Regla de placa | Mismo plan (martes) | BXA-204 (termina en 4) no aparece en las rutas | Captura `04-rutas-mapa.png` | ✔ |
| 3 | Vía sin pavimentar | Revisar la ruta de "Bodega Los Cerros" | La atiende EXA-305 (600 kg) | Captura `04-rutas-mapa.png` | ✔ |
| 4 | Mapa de Lima | Ver el mapa | Distritos, Centro Histórico, riesgo, sensible, sin pavimentar y neblina con su leyenda | Captura `04-rutas-mapa.png` | ✔ |
| 5 | Reporte del conductor | Conductor → Reportar un problema → Zona insegura → Aceptar | Aviso "Avisamos al planificador y recalculamos tu ruta" | `rutas.test.tsx` y `test_api.py` (CP-25, CP-39); captura `08-conductor-reportar.png` | ✔ |
| 6 | Zona nueva | Admin → Zonas del mapa → clics, nombre y tipo → Guardar | La zona aparece en la lista | `consigna.test.tsx` (CP-41); captura `06-zonas.png` | ✔ |
| 7 | Dashboard | Planificador → Dashboard | "Has ahorrado S/ … en combustible hoy" y árboles del Parque Zonal Huáscar | Captura `02-dashboard.png` | ✔ |

Capturas de estos escenarios en [Prototipos de interfaz](../02%20Diseno%20de%20la%20solucion/04%20Prototipos%20de%20interfaz.md).

## 5. Dictamen

El MVP cumple el 100 % de RF-01 a RF-07 (meta ≥ 70 %), con dos limitaciones declaradas sobre la fuente del tráfico y
de los incidentes. Cumple RNF-01, 02, 03, 05 y 07; RNF-04 y RNF-06 quedan diseñados y probados en local, y su
verificación final necesita el entorno de producción.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Resultados de pruebas y aceptación de la versión de Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
