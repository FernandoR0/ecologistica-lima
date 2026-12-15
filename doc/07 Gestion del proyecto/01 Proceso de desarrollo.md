[← Índice de documentación](../README.md)

# Gestión del proyecto y proceso de desarrollo

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.0.0 |
| Fecha | 15/12/2026 |

Este documento cubre la parte de gestión que pide RNF-07 ("documentar el proceso de desarrollo") y el entregable g
(documentación de gestión centralizada en `/doc`).

---

## 1. Enfoque de trabajo

El producto se construyó con **Scrum** en sprints de dos a tres semanas, con un backlog de historias de usuario
(US) y habilitadores técnicos (ENB) gestionado en Jira. Cada sprint cerró con revisión y retrospectiva.

EcoLogística Lima **reutiliza** ese producto base y lo adapta a la consigna de la evaluación sustitutoria (Lima Este:
SJL, El Agustino, Santa Anita y Ate).

## 2. Línea de tiempo

| Fase | Inicio | Fin | Objetivo | Puntos |
|---|---|---|---|:-:|
| Sprint 1 | 02/09/2026 | 15/09/2026 | Acceso por roles y registro de flota, conductores, clientes y pedidos con CI activo | 22 |
| Sprint 2 | 16/09/2026 | 29/09/2026 | Rutas optimizadas con Búsqueda Tabú en el mapa dentro de 45 s | 21 |
| Sprint 3 | 16/10/2026 | 29/10/2026 | Jornada y descansos, re-optimización, restricciones locales y auditoría de calidad | 23 |
| Sprint 4 | 30/10/2026 | 19/11/2026 | Indicadores, reportes, modo conductor, Green IT, pruebas E2E y SUS | 36 |
| Cierre del producto base | 20/11/2026 | 04/12/2026 | Reportes de cierre, video y sustentación | — |
| Adaptación a Lima (sustitutoria) | 15/12/2026 | 15/12/2026 | Requisitos RF/RNF/RES de Lima, ajustes del motor y de la interfaz, documentación en `/doc` | — |

```mermaid
gantt
  title EcoLogística Lima
  dateFormat  DD/MM/YYYY
  axisFormat  %d/%m
  section Producto base
  Sprint 1 :s1, 02/09/2026, 15/09/2026
  Sprint 2 :s2, 16/09/2026, 29/09/2026
  Sprint 3 :s3, 16/10/2026, 29/10/2026
  Sprint 4 :s4, 30/10/2026, 19/11/2026
  Cierre   :c1, 20/11/2026, 04/12/2026
  section Sustitutoria
  Adaptación a Lima :a1, 15/12/2026, 1d
```

## 3. Trabajo de la adaptación a Lima

| # | Tarea | Resultado |
|---|---|---|
| 1 | Analizar la consigna y la rúbrica | Matriz de RF-01 a RF-10, RNF-01 a RNF-07 y RES-01 a RES-12 |
| 2 | Contexto y datos de Lima | Depósito en SJL, clientes en los 4 distritos, zonas de riesgo, sensibles, neblina y vías sin pavimentar |
| 3 | Ajustes del motor | Regla de placa (D.S. N.º 033-2012-MTC), Centro Histórico, pavimento, neblina de invierno |
| 4 | Ajustes de la interfaz | Lenguaje de Lima en el modo conductor, reporte de problemas y zonas dibujadas por el administrador |
| 5 | Factibilidad | Presupuesto del MVP y ROI del GNV a 3 años |
| 6 | Pruebas | Backend, frontend, E2E, rendimiento y aceptación, con evidencias en `05 Pruebas/evidencias` |
| 7 | Documentación y presentación | Carpeta `/doc` completa según los entregables a–g |

## 4. Definición de terminado

Una tarea se considera terminada cuando:

1. Cumple sus criterios de aceptación (RF, RNF o RES).
2. Tiene pruebas automatizadas que pasan (pytest, Vitest o Playwright).
3. Pasa el análisis estático (`ruff` en el backend y ESLint con TypeScript estricto en el frontend).
4. Su documentación en `/doc` está actualizada.

## 5. Control de versiones e integración continua

- Repositorio Git con la rama `main` como rama estable y mensajes de commit con prefijo de tipo (`feat`, `fix`,
  `docs`, `test`).
- GitHub Actions ejecuta en cada *push*:

| Workflow | Qué valida |
|---|---|
| `ci.yml` | `ruff` e imagen Docker del backend; ESLint y compilación del frontend |
| `tests.yml` | pytest con cobertura, Vitest con cobertura y pruebas E2E con Playwright |
| `green-audit.yml` | Auditoría Lighthouse del frontend compilado (Green Software y rendimiento) |

## 6. Riesgos de la adaptación

| Riesgo | Respuesta |
|---|---|
| Waze y SIMAT requieren convenio; Google pide un perfil de facturación con prepago | Integración con Google implementada y lista para activarse con la clave; mientras tanto, perfil de hora punta y reportes manuales (RES-09) |
| Factores de las zonas (riesgo, neblina, sensibles) sin datos de campo | Se declaran como supuestos y se pueden cambiar desde *Administración → Zonas del mapa* |
| Plan gratuito de hosting con suspensión por inactividad | La demostración se hace en local; para producción se presupuesta un plan pagado (factibilidad) |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Proceso de desarrollo, línea de tiempo y trabajo de la adaptación a Lima |

[← Índice de documentación](../README.md)
