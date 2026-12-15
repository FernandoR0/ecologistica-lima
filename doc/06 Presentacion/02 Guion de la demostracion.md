[← Índice de documentación](../README.md)

# Guion de la demostración (10 minutos)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Versión | 1.0.0 |
| Fecha | 15/12/2026 |

## Preparación (antes de exponer)

```bash
cd backend && python -m app.seed && uvicorn app.main:app      # terminal 1
cd frontend && npm run dev                                     # terminal 2
```

Abrir `http://localhost:5173` en el navegador y, aparte, una ventana en modo celular (F12 → 390 × 844) para el
conductor. Tener abierto `http://localhost:8000/docs` (Swagger).

## Secuencia

| Min. | Diapositiva o pantalla | Qué decir y hacer |
|--:|---|---|
| 0:00 | Portada y problema | DistriRápido, 4 distritos de Lima Este, 22 % de entregas tarde, 3,5 t de CO₂ al mes |
| 1:00 | La solución | Cinco funciones; la clave es el motor con las reglas de Lima |
| 2:00 | Cómo decide el motor | Costo del tramo y tabla de reglas (placa, Centro, calles de tierra, riesgo, neblina, jornada) |
| 3:00 | App · Planificador → Rutas | **Generar rutas optimizadas**. Mientras calcula (≈ 30 s), explicar la Búsqueda Tabú. Mostrar el resumen FACTIBLE, el ahorro y las zonas del mapa |
| 4:30 | App · Tarjeta de EXA-305 | "Bodega Los Cerros está en una calle sin pavimentar: la atiende el eléctrico de 600 kg". Explicar qué placas no salieron hoy según la regla (por ejemplo, el martes no sale BXA-204 porque termina en 4) |
| 5:30 | App · Conductor (celular) | Siguiente entrega, **Cómo llegar**, **Entregado**. Luego **Reportar un problema → Zona insegura**: la ruta se recalcula |
| 6:30 | App · Admin → Zonas del mapa | Dibujar una zona de 4 puntos "Calle de tierra" tipo vía sin pavimentar y guardarla |
| 7:15 | App · Dashboard y Sostenibilidad | Frase de ahorro en soles, árboles del Parque Zonal Huáscar; descargar el PDF |
| 8:00 | Resultados | 30,7 s para 150 pedidos; 10,2 s re-optimizando; 100 % de RF-01 a RF-07; pruebas aprobadas |
| 8:45 | ROI del GNV | Al precio del caso no conviene; precio de equilibrio S/ 4,04 por m³ |
| 9:30 | Limitaciones y cierre | Activar Google con facturación, SIMAT/Waze CCP por convenio, OSRM, partición para 1 000 pedidos. Agradecer |

## Preguntas probables

| Pregunta | Respuesta corta |
|---|---|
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

[← Índice de documentación](../README.md)
