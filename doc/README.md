[← Volver al README principal](../README.md)

# Documentación de EcoLogística Lima

Toda la documentación del proyecto, ordenada según los entregables de la evaluación.

| Entregable | Documentos |
|---|---|
| **a. Análisis de requerimientos y factibilidad** | [01 Contexto logístico de Lima](01%20Analisis%20de%20requerimientos/01%20Contexto%20logistico%20de%20Lima.md) · [02 Requerimientos funcionales](01%20Analisis%20de%20requerimientos/02%20Requerimientos%20funcionales.md) · [03 Requerimientos no funcionales](01%20Analisis%20de%20requerimientos/03%20Requerimientos%20no%20funcionales.md) · [04 Restricciones](01%20Analisis%20de%20requerimientos/04%20Restricciones.md) · [05 Estándares y normas](01%20Analisis%20de%20requerimientos/05%20Estandares%20y%20normas.md) · [06 Análisis de factibilidad (ROI GNV y presupuesto)](01%20Analisis%20de%20requerimientos/06%20Analisis%20de%20factibilidad.md) |
| **b. Diseño de la solución** | [01 Arquitectura](02%20Diseno%20de%20la%20solucion/01%20Arquitectura.md) · [02 Diagramas UML](02%20Diseno%20de%20la%20solucion/02%20Diagramas%20UML.md) · [03 Base de datos](02%20Diseno%20de%20la%20solucion/03%20Base%20de%20datos.md) ([DDL](02%20Diseno%20de%20la%20solucion/modelo_fisico_postgresql.sql)) · [04 Prototipos de interfaz](02%20Diseno%20de%20la%20solucion/04%20Prototipos%20de%20interfaz.md) |
| **c. Implementación del MVP** | [01 Producto mínimo viable](03%20Implementacion%20del%20MVP/01%20Producto%20minimo%20viable.md) · código en [`backend/`](../backend) y [`frontend/`](../frontend) |
| **d. Documentación técnica** | [01 Manual de usuario](04%20Documentacion%20tecnica/01%20Manual%20de%20usuario.md) · [02 Manual de administrador](04%20Documentacion%20tecnica/02%20Manual%20de%20administrador.md) · [03 API REST (Swagger)](04%20Documentacion%20tecnica/03%20API%20REST%20%28Swagger%29.md) ([openapi.json](04%20Documentacion%20tecnica/openapi.json)) · [04 Documentación del código](04%20Documentacion%20tecnica/04%20Documentacion%20del%20codigo.md) |
| **e. Pruebas** | [01 Plan de pruebas](05%20Pruebas/01%20Plan%20de%20pruebas.md) · [02 Casos de prueba](05%20Pruebas/02%20Casos%20de%20prueba.md) · [03 Resultados de aceptación](05%20Pruebas/03%20Resultados%20de%20aceptacion.md) · [04 Resultados de rendimiento](05%20Pruebas/04%20Resultados%20de%20rendimiento.md) · [evidencias](05%20Pruebas/evidencias) |
| **f. Presentación** | [01 Presentación (Marp)](06%20Presentacion/01%20Presentacion.md) · [02 Guion de la demostración](06%20Presentacion/02%20Guion%20de%20la%20demostracion.md) |
| **g. Repositorio** | Frontend y backend separados ([`frontend/`](../frontend), [`backend/`](../backend)); documentación técnica, funcional y de gestión en esta carpeta `/doc` |
| **Gestión del proyecto** | [01 Proceso de desarrollo](07%20Gestion%20del%20proyecto/01%20Proceso%20de%20desarrollo.md) |

## Resumen de resultados

| Indicador | Resultado | Meta |
|---|--:|--:|
| RF-01 a RF-07 implementados | 7 de 7 (100 %) | ≥ 70 % |
| Planificación de 150 pedidos con 15 vehículos | 30,7 s (máximo de 5 corridas) | ≤ 45 s |
| Re-optimización de 100 pedidos con 14 vehículos | 10,2 s | < 30 s |
| Reducción de km y CO₂ con los datos de Lima | -28,6 % y -28,7 % | — |
| Pruebas automatizadas | 81 backend · 107 frontend · 28 E2E, todas aprobadas | 100 % |
| Cobertura | 95 % backend · 98,7 % frontend | ≥ 80 % |
| Presupuesto estimado del MVP | S/ 398 245 | ≤ S/ 500 000 |
| ROI del GNV a 3 años al precio del caso | Negativo; equilibrio en S/ 2,52-4,04 por m³ | — |

[← Volver al README principal](../README.md)
