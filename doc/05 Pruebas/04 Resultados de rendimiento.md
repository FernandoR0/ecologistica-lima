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
| Planificación | 150 | 15 | 30 s | 5 | 30,5 s | 30,7 s | 30,7 s | 0 | ≤ 45 s | ✔ |
| Re-optimización | 100 | 14 | 10 s | 5 | 10,2 s | 10,2 s | 10,2 s | 0 | < 30 s | ✔ |

Detalle por corrida:

| Corrida | Planificación | Rutas | km | CO₂ (kg) | Re-optimización | Rutas | km | CO₂ (kg) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 30,4 s | 9 | 245,2 | 25,75 | 10,2 s | 6 | 178,9 | 13,14 |
| 2 | 30,7 s | 9 | 230,5 | 18,58 | 10,2 s | 7 | 162,8 | 21,65 |
| 3 | 30,4 s | 8 | 234,9 | 20,90 | 10,2 s | 5 | 158,2 | 10,60 |
| 4 | 30,4 s | 11 | 279,1 | 35,50 | 10,2 s | 7 | 182,9 | 16,16 |
| 5 | 30,4 s | 8 | 206,8 | 17,05 | 10,2 s | 6 | 159,8 | 13,29 |

**Lectura.** El tiempo lo fija el límite de la Búsqueda Tabú: el motor usa todo el tiempo disponible para mejorar la
solución y se detiene en el límite. El sobrecosto (armar la matriz, simular y guardar) es de 0,2 a 0,7 s. Así queda un
margen de 14 s frente a la meta de 45 s. Si el equipo de producción es más lento, se puede bajar el límite en
*Administración*. Ninguna corrida dejó pedidos sin asignar.

## 2. Plan de demostración (seed de Lima)

| Indicador | Valor |
|---|--:|
| Pedidos / vehículos disponibles | 20 / 4 (uno con restricción de placa el martes) |
| Tiempo de cálculo | 30,0 s |
| Distancia optimizada vs. secuencial | 58,80 km vs. 82,34 km (-28,6 %) |
| CO₂ optimizado vs. secuencial | 11,12 kg vs. 15,61 kg (-28,7 %) |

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

[← Índice de documentación](../README.md)
