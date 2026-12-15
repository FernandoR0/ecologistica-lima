[← Índice de documentación](../README.md)

# Manual de usuario

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima, optimizador de rutas sostenibles de última milla para DistriRápido |
| Ámbito | San Juan de Lurigancho, El Agustino, Santa Anita y Ate |
| Versión | 1.0.0 |
| Fecha | 15/12/2026 |
| Autor | Fernando Rodrigo Chaupis Espinoza |

---

## 1. Ingreso

1. Abre la dirección del sistema desde una computadora o un celular (en local: `http://localhost:5173`).
2. Inicia sesión con el correo y la contraseña que te dio el administrador.
3. Si te equivocas 3 veces, la cuenta se bloquea 15 minutos.

Cada rol ve solo su menú:

| Pantalla | ADMIN | PLANIFICADOR | CONDUCTOR | AUDITOR |
|---|:-:|:-:|:-:|:-:|
| Dashboard | ✔ | ✔ | | ✔ |
| Rutas | ✔ | ✔ | | Solo lectura |
| Mi ruta | | | ✔ | |
| Pedidos, Flota, Conductores y Clientes | ✔ | ✔ | | |
| Sostenibilidad | ✔ | ✔ | ✔ | ✔ |
| Administración | ✔ | | | Solo lectura y exportación |
| Encuesta SUS | ✔ | ✔ | ✔ | ✔ |

## 2. Planificador

1. **Flota.** Registra cada vehículo con placa, tipo (camioneta, furgón o moto), capacidad en kg y m³, combustible
   (diésel, gasolina, GLP, GNV o eléctrico), rendimiento, año de fabricación, valor de adquisición y seguros. El
   sistema calcula el factor de emisión y marca si el vehículo no puede entrar al Centro Histórico (diésel de más de
   15 años).
2. **Conductores.** Nombre, DNI, licencia y categoría, experiencia, teléfono, horario, jornada máxima (hasta 8 h),
   vehículo asignado y, si sale desde su casa, su punto de partida.
3. **Clientes.** Dirección, distrito, punto de referencia (muy útil en SJL: "frente al mercado", "subiendo la escalera
   amarilla"), restricciones de acceso, horario en que recibe y días de atención. Para ubicarlo, escribe la dirección o
   un lugar conocido en **Buscar dirección o lugar de referencia** (por ejemplo, "Av. Próceres 1200" o "Parque Zonal
   Huiracocha"), pulsa **Buscar** y elige el resultado. Si el lugar no aparece (por ejemplo, "Mz. C Lote 5, AA.HH."),
   toca el mapa; el pin se puede arrastrar. Solo se aceptan puntos dentro de la zona de reparto.
4. **Pedidos.** Elige el cliente e indica peso, volumen, prioridad (express, estándar o económico) y tipo de producto.
   El código (PED-0001…) lo pone el sistema. Si dejas vacía la dirección, la ubicación o la ventana, se usan las del
   cliente. **Cancelar** un pedido que ya está en una ruta la recalcula sin él.
5. **Rutas → Generar rutas optimizadas.** El motor (Búsqueda Tabú) reparte los pedidos entre los vehículos y muestra en
   el mapa:
   - los tramos coloreados por congestión (verde fluida, ámbar moderada, rojo hora punta);
   - las zonas: Centro Histórico, zonas de riesgo, zonas sensibles, vías sin pavimentar, neblina y límites distritales;
   - una tarjeta por vehículo con la hora de cada parada y su descanso.

   Ten en cuenta:
   - Los vehículos con restricción de placa ese día no se usan (por ejemplo, el martes no salen las placas terminadas
     en 3 o 4).
   - Los pedidos en calles sin pavimentar solo se asignan a vehículos de hasta 1 000 kg.
   - Lo que no se pudo asignar aparece como "sin asignar".
6. **Registrar incidente y re-optimizar.** Elige la ruta, el tipo (tráfico, accidente, bloqueo de vía, neblina o clima,
   zona insegura, avería, pedido nuevo o cancelación), la hora y la demora, y pulsa **Re-optimizar**. Solo se recalculan
   las paradas pendientes; si es avería, las entregas se pasan a otros vehículos.
7. **Ver foto.** En la lista de paradas, **📷 Ver foto** muestra la evidencia de entrega.

## 3. Conductor

En **Mi ruta de hoy** ves cuántas entregas llevas ("Entregadas 1 de 4") y la siguiente ("Ahora vas a · 2 de 4") con
dirección, referencia, hora estimada y alertas de tráfico, en letra y botones grandes.

1. **🧭 Cómo llegar a (cliente):** abre Google Maps con el camino desde donde estás.
2. **📷 Tomar foto de la entrega (opcional):** abre la cámara.
3. **✔ Entregado a (cliente):** aparece "Entregado a … a las HH:MM" y pasas a la siguiente entrega.
4. **📣 Reportar un problema en la ruta:** elige lo que pasa y confirma. Tu ruta se recalcula y verás el nuevo orden.

   | Botón | Cuándo usarlo |
   |---|---|
   | 🚦 Mucho tráfico | Estás parado en un embotellamiento |
   | 💥 Accidente en la vía | Hay un choque que bloquea el paso |
   | 🚧 Vía cerrada | Obra, feria o calle tomada |
   | 🌫️ Neblina, poca visibilidad | Mañanas de invierno en las partes altas |
   | ⚠️ Zona insegura | Te sientes en riesgo o te avisaron de robos |
   | 🔧 Se malogró el carro | El vehículo no puede seguir: tus entregas pasan a otro vehículo |

**Sin señal.** La aplicación abre igual y muestra la ruta guardada con el aviso 📴. Las entregas que marques se guardan
en el celular y se envían solas al volver la señal ("⏳ entregas pendientes de enviar"). Para reportar un problema sin
señal, llama al planificador. Sal de la aplicación solo cuando ya no haya entregas pendientes de enviar.

## 4. Sostenibilidad

- Indicadores del día: km, CO₂, combustible ahorrado (litros y soles), entregas dentro de su ventana, ahorro frente a
  la ruta sin optimizar y árboles equivalentes ("Has ahorrado S/ … en combustible hoy").
- **Descargar reporte PDF:** emisiones por ruta, costo del ciclo de vida de la flota, créditos de carbono y avance a la
  meta de cero neto para un rango de fechas.
- **Plan de compensación:** árboles necesarios (Árboles para Lima, Parque Zonal Huáscar, Lomas de Lima) y costo en
  bonos de carbono.

## 5. Encuesta SUS

En **Encuesta SUS** escribes tu código (P1, P2…), tu perfil, marcas las tareas que completaste y respondes las 10
afirmaciones de 1 a 5. Cada código responde una sola vez.

## 6. Preguntas frecuentes

- *¿Por qué un pedido quedó "sin asignar"?* No cabe en ningún vehículo por peso o volumen, su ventana es imposible, pasa
  la jornada del conductor, está en el Centro Histórico y solo hay vehículos restringidos, o está en una calle sin
  pavimentar y no hay vehículos livianos disponibles.
- *¿Por qué no salió un vehículo?* Tiene restricción de placa ese día o ya está en reparto.
- *¿Por qué no puedo desactivar un vehículo, conductor o cliente?* Tiene entregas o pedidos pendientes; el mensaje dice
  qué hacer.
- *¿Por qué la ruta evita una zona aunque sea más corta?* Es una zona de riesgo, sensible o con neblina; el motor la
  usa solo si el desvío sale mucho más caro.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Manual de usuario para Lima Este: reporte del conductor, zonas nuevas y regla de placa |

[← Índice de documentación](../README.md)
