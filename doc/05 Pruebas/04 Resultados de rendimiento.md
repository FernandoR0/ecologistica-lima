[← Índice de documentación](../README.md)

# Resultados de rendimiento

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Fecha de ejecución | 15/12/2026 |
| Equipo | Laptop Windows 11, Python 3.12, un solo proceso |
| Evidencia | [rendimiento-prueba-carga.txt](evidencias/rendimiento-prueba-carga.txt), [e2e-playwright-chromium.txt](evidencias/e2e-playwright-chromium.txt) |

---

## 1. Motor de optimización (RNF-01)

Comando (desde `backend/`):

```bash
python -m scripts.prueba_carga 30 5
```

El script genera pedidos aleatorios dentro de Lima Este, con ventanas, pesos y prioridades variados, y usa las zonas
del seed (Centro Histórico, riesgo, sensible, sin pavimentar y neblina) con el modo invierno activado, que es el caso
más exigente. La flota mezcla diésel, gasolina, GNV y eléctricos.

| Escenario | Pedidos | Vehículos | Límite del motor | Repeticiones | Promedio | P95 | Máximo | Sin asignar | Meta | Resultado |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|:-:|
| Planificación | 150 | 15 | 30 s | 5 | 25,5 s | 29,4 s | 29,4 s | 0 | ≤ 45 s | ✔ |
| Re-optimización | 100 | 14 | 10 s | 5 | 8,0 s | 9,2 s | 9,2 s | 0 | < 30 s | ✔ |

Detalle por corrida:

| Corrida | Planificación | Rutas | km | CO₂ (kg) | Re-optimización | Rutas | km | CO₂ (kg) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 29,4 s | 10 | 254,7 | 27,29 | 7,2 s | 6 | 184,8 | 13,42 |
| 2 | 25,4 s | 10 | 231,9 | 19,09 | 7,2 s | 7 | 179,8 | 24,09 |
| 3 | 25,4 s | 8 | 242,1 | 23,67 | 9,2 s | 6 | 175,8 | 11,47 |
| 4 | 21,6 s | 12 | 287,9 | 35,90 | 8,2 s | 7 | 192,8 | 16,78 |
| 5 | 25,4 s | 8 | 207,3 | 19,04 | 8,2 s | 6 | 187,3 | 14,71 |

**Lectura.** El tiempo lo fija el límite de la Búsqueda Tabú: el motor usa 70 % del límite (21 s) en la búsqueda
principal y hasta 2 reparaciones de 4 s cada una cuando la simulación con hora punta muestra que una ruta pasaría la
jornada del conductor (la corrida 1 usó las dos; la 2, la 3 y la 5, una; la 4, ninguna). El máximo queda en 29,4 s, con un margen de
15,6 s frente a la meta de 45 s. Si el equipo de producción es más lento, se puede bajar el límite en
*Administración*. Ninguna corrida dejó pedidos sin asignar.

## 2. Plan de demostración (seed de Lima)

| Indicador | Valor |
|---|--:|
| Pedidos / vehículos disponibles | 20 / 4 (uno con restricción de placa el martes) |
| Tiempo de cálculo | 21,0 s |
| Distancia optimizada vs. secuencial | 57,22 km vs. 74,00 km (-22,7 %) |
| CO₂ optimizado vs. secuencial | 12,05 kg vs. 16,85 kg (-28,5 %) |

## 3. Interfaz y API (Playwright, Chromium, entorno local)

| Métrica | Resultado | Presupuesto | Resultado |
|---|--:|--:|:-:|
| TTFB de la pantalla de acceso | 3 ms | < 800 ms | ✔ |
| FCP | 92 ms | < 1 800 ms | ✔ |
| LCP | 92 ms | < 2 500 ms | ✔ |
| Bytes transferidos en el acceso | 82 101 B | Referencia | — |
| `GET /api/pedidos` | 20 ms | < 500 ms | ✔ |
| `GET /api/vehiculos` | 9 ms | < 500 ms | ✔ |
| `GET /api/conductores` | 15 ms | < 500 ms | ✔ |
| `GET /api/clientes` | 10 ms | < 500 ms | ✔ |
| `GET /api/indicadores` | 7 ms | < 500 ms | ✔ |
| Disponibilidad: 10 sondeos a `/login` y `/api/health` | 10/10 y 10/10 (p95 7 ms) | 100 % | ✔ |

Son mediciones locales (sin la latencia de una red móvil). En producción, con 3G en SJL, los tiempos de red se
sumarían; por eso se comprimen las respuestas y el modo conductor funciona sin conexión.

## 4. Conclusión

Se cumplen RNF-01 (≤ 45 s para 150 pedidos y 15 vehículos; re-optimización < 30 s) con margen, y los listados de la API
responden muy por debajo de 500 ms. Para RNF-04 (1 000 pedidos, 50 vehículos) se propone la partición por distrito
descrita en la [Arquitectura](../02%20Diseno%20de%20la%20solucion/01%20Arquitectura.md), porque cada partición tiene el tamaño ya
probado aquí.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Resultados de rendimiento del motor, la interfaz y la API |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
