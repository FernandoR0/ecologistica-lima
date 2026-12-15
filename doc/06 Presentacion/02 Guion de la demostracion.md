[← Índice de documentación](../README.md)

# Guion de la demostración (10 minutos)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

## Preparación (antes de exponer)

```bash
docker compose up -d db                                        # PostgreSQL 16 (o deja DATABASE_URL vacío para SQLite)
cd backend && python -m app.seed --reiniciar && uvicorn app.main:app   # terminal 1
cd frontend && npm run dev                                     # terminal 2
```

`python -m app.seed --reiniciar` borra todo y vuelve a cargar los datos de demostración: ejecútalo antes de cada
ensayo (sin `--reiniciar` solo carga los datos si la base está vacía). El trazado por calles
usa el servidor público de OSRM; sin internet el mapa dibuja líneas rectas y la demo sigue funcionando.

Abrir `http://localhost:5173` en el navegador y, aparte, una ventana en modo celular (F12 → 390 × 844) para el
conductor. Tener abierto `http://localhost:8000/docs` (Swagger).

## Secuencia

| Min. | Diapositiva o pantalla | Qué decir y hacer |
|--:|---|---|
| 0:00 | Portada y problema | DistriRápido, 4 distritos de Lima Este, 22 % de entregas tarde, 3,5 t de CO₂ al mes |
| 1:00 | La solución | Cinco funciones; la clave es el motor con las reglas de Lima |
| 2:00 | Cómo decide el motor | Función objetivo: km × emisiones (combustible y CO₂) + minutos de viaje con hora punta + retrasos sobre la ventana + pedidos no atendidos. Tabla de reglas (placa, Centro, calles de tierra, riesgo, neblina, jornada) |
| 3:00 | App · Planificador → Rutas | **Generar rutas optimizadas**. Mientras calcula (≈ 20 s), explicar la Búsqueda Tabú. Mostrar el resumen FACTIBLE, el ahorro, las rutas por las calles y, debajo del mapa, las **rutas alternas más seguras** (trazo azul) que evitan Ciudad Satélite |
| 4:30 | App · Tarjeta de EXA-305 | "Bodega Los Cerros está en una calle sin pavimentar: la atiende el eléctrico de 600 kg". Explicar qué placas no salieron hoy según la regla (por ejemplo, el martes no sale BXA-204 porque termina en 4) |
| 5:30 | App · Conductor (celular) | Siguiente entrega, **Cómo llegar**, **Entregado**. Luego **Reportar un problema → Zona insegura**: la ruta se recalcula |
| 6:30 | App · Admin → Zonas del mapa | Dibujar una zona de 4 puntos "Calle de tierra" tipo vía sin pavimentar y guardarla |
| 7:15 | App · Dashboard y Sostenibilidad | Frase de ahorro en soles, árboles del Parque Zonal Huáscar; descargar el PDF |
| 8:00 | Resultados | 29,4 s para 150 pedidos; 9,2 s re-optimizando; 100 % de RF-01 a RF-07; pruebas aprobadas |
| 8:45 | ROI del GNV | Al precio del caso no conviene; precio de equilibrio S/ 4,04 por m³ |
| 9:30 | Limitaciones y cierre | Activar Google con facturación, SIMAT/Waze CCP por convenio, OSRM, partición para 1 000 pedidos. Agradecer |

## Preguntas probables

| Pregunta | Respuesta corta |
|---|---|
| ¿Cómo funciona la Búsqueda Tabú? | Parte de una solución inicial (`PATH_CHEAPEST_ARC`: cada ruta toma el arco más barato). En cada paso prueba movimientos locales (mover una parada a otra ruta o posición, intercambiar dos paradas, 2-opt) y acepta el mejor aunque empeore, para salir de óptimos locales. Los movimientos recientes quedan en una **lista tabú** por unas iteraciones para no deshacerlos y no ciclar; el **criterio de aspiración** permite un movimiento tabú si mejora la mejor solución conocida. Se detiene al llegar al límite de tiempo y devuelve la mejor solución |
| ¿La programaste tú o es una librería? | El modelo es propio (`vrptw.py`: función objetivo Green VRP, ventanas blandas, capacidades, jornada con descanso, placa, Centro, pavimento, riesgo, neblina, hora punta y reparación de jornada). La búsqueda usa la implementación de Búsqueda Tabú de OR-Tools (Apache 2.0), igual que se usa PostgreSQL en vez de escribir una base de datos |
| ¿El tiempo está en la función objetivo? | Sí: `peso_tiempo × minutos` por tramo, con la velocidad media de la jornada de cada vehículo según la hora punta. 70 unidades por minuto ≈ sueldo del conductor por minuto frente al costo por km (`test_el_tiempo_esta_en_la_funcion_objetivo`) |
| ¿Y si la hora punta hace que no termine a tiempo? | Después de resolver se simula minuto a minuto con la hora punta, la neblina y los descansos; si una ruta pasa la jornada, se recorta su tope y se vuelve a resolver |
| ¿Las distancias son reales? | La optimización usa línea recta × 1,3 (una matriz de 150 × 150 por calles necesita un OSRM propio). El mapa sí dibuja cada ruta por las calles con OSRM y sugiere la alterna más segura si un tramo pasa por una zona de riesgo |
| ¿La Ley N.º 30224 es la Ley de Tránsito? | Se respetó la que cita el caso, pero esa ley crea el INACAL; la jornada y los descansos vienen de la Ley N.º 27181 y sus reglamentos del MTC. Los valores son parámetros ajustables |
| ¿Por qué Búsqueda Tabú y no un genético? | Maneja bien ventanas y capacidades con restricciones duras, evita ciclos con su memoria y OR-Tools la tiene probada; un genético exigiría reparar soluciones inválidas |
| ¿Usa tráfico real? | La integración con Google Maps Routes API está programada y probada (`services/trafico.py`, `test_trafico.py`), pero no se activó: Google pide un perfil de facturación con prepago. En la demo se usa el perfil de hora punta y lo dice la pantalla Rutas. Waze y SIMAT requieren convenio |
| ¿Cómo llegaría a 1 000 pedidos? | Partiendo el problema por distrito y resolviendo cada parte en paralelo con su flota |
| ¿Por qué el GNV sale negativo? | Con S/ 12,50 por m³ el km en GNV cuesta más que en diésel; el cálculo está en `roi_gnv.py` |
| ¿Cómo se protegen los datos? | Roles, contraseñas con bcrypt, bloqueo tras 3 intentos, bitácora y sin datos médicos (Ley N.º 29733) |

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Guion de 10 minutos y preguntas probables |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
