[← Índice de documentación](../README.md)

# Contexto logístico de Lima Este

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima - Optimizador de rutas sostenibles para DistriRápido S.A.C. |
| Curso | Taller de Proyectos 2 - Ingeniería de Sistemas e Informática, Universidad Continental |
| Evaluación | Sustitutoria 2026-10 |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

---

## 1. La empresa y su operación

DistriRápido S.A.C. es un operador logístico (ficticio) con depósito en San Juan de Lurigancho. Hace más de 250 entregas
diarias a bodegas, mercados y pequeños comercios de cuatro distritos de Lima Este: **San Juan de Lurigancho (SJL), El
Agustino, Santa Anita y Ate**. Su flota es de 15 camionetas, mayormente diésel.

| Problema del caso | Dato | Cómo lo ataca el sistema |
|---|---|---|
| Congestión en la Av. Próceres de la Independencia y la Av. Fernando Belaúnde Terry | Horas punta 7:00-9:00 y 17:00-20:00 | Perfil de velocidad por hora (25 km/h normal, 15 km/h en punta) y tramos coloreados por congestión |
| Costos operativos altos | Combustible y mantenimiento = 35 % del costo total | Objetivo de menor distancia y consumo; costo del ciclo de vida por vehículo |
| Impacto ambiental | ≈ 3,5 t de CO₂ al mes | Green VRP: el CO₂ de cada vehículo pesa en la función objetivo; plan de compensación |
| Entregas fuera de horario | 22 % de las entregas | Ventanas de tiempo con penalidad por minuto de retraso; indicador de cumplimiento |

## 2. Área de reparto

- Los límites distritales del mapa se obtuvieron de OpenStreetMap (© colaboradores de OpenStreetMap, licencia ODbL) y se
  simplificaron para que el mapa cargue rápido con conexiones lentas (`backend/app/data/distritos.json`).
- El depósito se ubica en SJL, junto a la Av. Próceres de la Independencia (-11.9930, -77.0095).
- La API solo acepta coordenadas dentro del rectángulo de Lima Este (latitud -12.12 a -11.85, longitud -77.10 a
  -76.78): un pedido con coordenadas de otra ciudad se rechaza antes de llegar al motor.

## 3. Características de las vías

| Característica | Dónde | Efecto en la operación | Tratamiento en el sistema |
|---|---|---|---|
| Ejes congestionados | Av. Próceres de la Independencia, Av. Fernando Belaúnde Terry, Panamericana Norte | Tiempos de viaje inciertos en hora punta | Velocidad de hora punta, alertas de tráfico al conductor, re-optimización ante incidentes |
| Calles sin pavimentar | Cerros y laderas de SJL | Atascos y daños a vehículos pesados | Zona `NO_PAVIMENTADA`: solo vehículos de hasta 1 000 kg atienden esos pedidos (RES-12) |
| Zonas con incidencia de robos | Ciudad Satélite de Santa Anita, cerros de SJL | Riesgo para conductor y mercadería | Zona `RIESGO`: los tramos que la cruzan cuestan 1,5 veces más, así el motor busca otra ruta (RES-10) |
| Neblina de invierno | Partes altas de SJL, junio a setiembre | Baja visibilidad de 6:00 a 8:00 | Zona `NEBLINA`: costo × 1,3 en invierno y 25 % más de tiempo entre 6:00 y 8:00 (RES-11) |
| Colegios, hospitales y parques | Toda el área | Ruido y riesgo para peatones | Zona `SENSIBLE`: costo × 1,2 para que el motor la evite si hay alternativa (RES-03) |
| Centro Histórico de Lima | Cercado de Lima | Restricción a vehículos contaminantes | Zona `RESTRINGIDA`: diésel de más de 15 años no entra (RF-01, RES-04) |
| Direcciones sin nomenclatura | SJL ("Altura de la cuadra 20, Mz. C, Lote 5") | El conductor no encuentra el punto | Punto de referencia en cliente y pedido, y ubicación marcada en el mapa (RF-02) |
| Cortes de luz y poca cobertura | SJL | El conductor pierde la ruta | Modo sin conexión: la ruta queda guardada en el celular y las entregas se envían al volver la señal (RNF-06) |

Los polígonos de riesgo, neblina, vías sin pavimentar y zonas sensibles que trae el seed son **aproximados y de
demostración**. En operación, el administrador los dibuja en *Administración → Zonas del mapa* con información de la
PNP, la municipalidad o los reportes de los conductores (RES-09).

## 4. Normativa considerada

| Norma (según el caso) | Qué exige | Dónde se aplica |
|---|---|---|
| D.S. N.º 033-2012-MTC | Restricción vehicular por último dígito de placa | Regla de placa por día de la semana; regla inicial: lunes 1 y 2, martes 3 y 4, miércoles 5 y 6, jueves 7 y 8, viernes 9 y 0. El vehículo restringido no entra al plan del día |
| Ley N.º 30224 (Ley de Tránsito, según el caso) | Jornada máxima de 8 horas y descanso obligatorio | Jornada de 480 min por conductor y 60 min de descanso al superar 4 horas de conducción |
| Ley N.º 29733 | Protección de datos personales | Datos mínimos del conductor (sin datos médicos), contraseñas con bcrypt, roles, bitácora y el conductor solo ve su ruta |
| Municipalidad de Lima | Restricciones en el Centro Histórico | Zona restringida para diésel de más de 15 años |
| MTC | Licencias por categoría | La categoría de licencia del conductor debe corresponder al vehículo asignado |

**Nota sobre las normas citadas.** Se respetan los números de norma que da el caso. Al revisarlos se observó que la
Ley N.º 30224 corresponde a la creación del Sistema Nacional para la Calidad (INACAL); la jornada y los descansos de
conducción se regulan en la Ley N.º 27181 (Ley General de Transporte y Tránsito Terrestre) y sus reglamentos del MTC
(D.S. N.º 016-2009-MTC, Reglamento Nacional de Tránsito, y D.S. N.º 017-2009-MTC, Reglamento Nacional de
Administración de Transporte). La restricción por placa también debe confirmarse con la ordenanza vigente. Los valores
que usa el sistema (8 h de jornada, 1 h de descanso cada 4 h, días por placa) son parámetros que el administrador
puede ajustar si la norma vigente cambia.

## 5. Horas punta

| Franja | Velocidad usada por el motor |
|---|---|
| 7:00 - 9:00 | 15 km/h |
| 9:00 - 17:00 | 25 km/h |
| 17:00 - 20:00 | 15 km/h |

El color de cada tramo sale de su velocidad media: verde desde 22 km/h, amarillo de 16 a 21 km/h y rojo hasta 15 km/h.

Los valores son parámetros editables en *Administración → Parámetros del motor*. El caso pide además datos de tráfico en
tiempo real (Waze o Google Maps). El sistema tiene implementada la consulta a **Google Maps Routes API** con tráfico
real para cada ruta, pero en la demostración no está activa (Google exige un perfil de facturación con prepago), así
que usa el perfil de hora punta. Los incidentes que registran el
planificador o los conductores son la carga manual que admite RES-09. Waze for Cities y SIMAT exigen un convenio con
una entidad pública (ver la factibilidad técnica).

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Contexto de Lima Este para la evaluación sustitutoria |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
