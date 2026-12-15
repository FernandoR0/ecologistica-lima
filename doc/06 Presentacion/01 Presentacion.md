---
marp: true
theme: default
paginate: true
title: EcoLogística Lima
---

<!--
Presentación en formato Marp. Para verla como diapositivas: extensión "Marp for VS Code" o
`npx @marp-team/marp-cli "01 Presentacion.md" --pptx` (también --pdf). Duración sugerida: 10 minutos.
-->

# EcoLogística Lima

**Rutas de última milla más cortas, seguras y con menos CO₂ para DistriRápido**

San Juan de Lurigancho · El Agustino · Santa Anita · Ate

Fernando Rodrigo Chaupis Espinoza · Taller de Proyectos 2 · Universidad Continental · 2026

<!-- Presentarse y decir en una frase qué resuelve el sistema. -->

---

## El problema

- 15 camionetas, más de 250 entregas al día en 4 distritos
- Combustible y mantenimiento: 35 % del costo total
- 22 % de entregas fuera de horario
- 3,5 t de CO₂ al mes sin medición ni meta
- Lima Este: tráfico, calles de tierra en los cerros, neblina en invierno, zonas con robos, restricción por placa

<!-- Recalcar que no es solo distancia: en SJL una camioneta pesada no sube a las laderas. -->

---

## La solución

1. Registrar flota, conductores, clientes y pedidos con ubicación en el mapa
2. Generar con un clic las rutas de todos los vehículos (**VRPTW + Green VRP, Búsqueda Tabú**)
3. Verlas en el mapa con congestión por tramo y zonas de Lima
4. Re-optimizar ante tráfico, accidentes, averías, neblina o zonas inseguras, **también desde el celular del conductor**
5. Medir ahorro de km, soles y CO₂; reporte PDF y plan de compensación

---

## Cómo decide el motor

**Costo del tramo** = distancia × (1 + peso CO₂ × emisión del vehículo) × riesgo × sensible × neblina

| Regla de Lima | Efecto |
|---|---|
| Placa por día | El vehículo restringido no sale |
| Centro Histórico | Diésel de más de 15 años no entra |
| Calles sin pavimentar | Solo vehículos ≤ 1 000 kg |
| Riesgo / sensible | Tramos 1,5 / 1,2 veces más caros |
| Neblina (jun-set) | 1,3 veces más caro y 25 % más lento de 6:00 a 8:00 |
| Jornada | 8 h con 1 h de descanso cada 4 h |

---

## Demo: rutas en el mapa

![w:900](../02%20Diseno%20de%20la%20solucion/prototipos/04-rutas-mapa.png)

<!-- Señalar las zonas: Centro, Ciudad Satélite, laderas de SJL. Bodega Los Cerros la atiende el eléctrico de 600 kg. -->

---

## Demo: el conductor

![h:480](../02%20Diseno%20de%20la%20solucion/prototipos/07-modo-conductor.png) ![h:480](../02%20Diseno%20de%20la%20solucion/prototipos/08-conductor-reportar.png)

Botones grandes, lenguaje sencillo, funciona sin señal y **reporta un problema con un toque**.

---

## Demo: zonas dibujadas por el administrador

![w:760](../02%20Diseno%20de%20la%20solucion/prototipos/06-zonas.png)

Carga manual de datos que permite RES-09: calles de tierra, neblina, colegios, robos reportados.

---

## Resultados

| Indicador | Resultado | Meta |
|---|--:|--:|
| 150 pedidos / 15 vehículos | **30,7 s** máx. | ≤ 45 s |
| Re-optimización (100 pedidos) | **10,2 s** | < 30 s |
| Km con los datos de Lima | **-28,6 %** | — |
| CO₂ con los datos de Lima | **-28,7 %** | — |
| RF-01 a RF-07 implementados | **100 %** | ≥ 70 % |
| Pruebas | 81 + 107 + 28 E2E, todas aprobadas | — |

---

## ¿Conviene migrar a GNV?

| Rendimiento | Precio GNV | ROI a 3 años |
|---|--:|--:|
| 12 km/m³ | S/ 12,50 (caso) | -397,9 % |
| 12 km/m³ | S/ 4,00 | 1,8 % |
| 12 km/m³ | S/ 2,00 | 95,8 % |

- Al precio del caso, el GNV cuesta más por km que el diésel
- Precio de equilibrio: **S/ 4,04 por m³** (12 km/m³)
- Evita entre 5,7 y 19,3 t de CO₂ al año

**Recomendación:** optimizar rutas primero; GNV solo si el precio baja del equilibrio.

---

## Presupuesto y estándares

- MVP a producción: **S/ 398 245** (tope S/ 500 000), 6 meses, equipo de 7-9 personas
- Operación: S/ 120 000 al año
- ISO/IEC 25010 · OWASP Top 10 · WCAG 2.1 AA · Green Software · W3C · ISO 14083

---

## Limitaciones y siguientes pasos

- Tráfico en tiempo real: integración con Google lista, sin activar (requiere facturación con prepago); Waze y SIMAT requieren convenio
- Red vial real (OSRM) en lugar de línea recta × factor vial
- 1 000 pedidos: partición por distrito y trabajadores en paralelo
- Prueba piloto con conductores en SJL

---

# Gracias

Repositorio con código, `/doc` y pruebas · Swagger en `/docs`

Usuarios de demostración: `planificador@ecologistica.pe` · `conductor@ecologistica.pe`
