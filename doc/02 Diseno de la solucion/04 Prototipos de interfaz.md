[← Índice de documentación](../README.md)

# Prototipos de interfaz

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

Prototipos de alta fidelidad: son capturas del MVP funcionando con los datos de demostración de Lima, tomadas con
Playwright (escritorio 1366 × 900 y celular 390 × 844).

## Prototipo interactivo

**[prototipos/prototipo-interactivo.html](prototipos/prototipo-interactivo.html)** es un prototipo navegable (tipo
Figma) hecho con estas pantallas: se descarga la carpeta `prototipos` y se abre el archivo en el navegador. Cada pantalla
tiene zonas que se pueden tocar (menú lateral, "Ingresar", "Reportar un problema", botones de reporte), un menú con
todas las pantallas, la opción de resaltar las zonas táctiles y, al costado, qué requisito cumple cada una. Se puede
recorrer solo con el teclado (Tab y Enter), como pide WCAG 2.1.

Recorridos que permite:

1. **Planificador:** Acceso → Dashboard → Pedidos → Rutas y mapa → Sostenibilidad.
2. **Conductor:** Acceso → Mi ruta de hoy → Reportar un problema → la ruta se recalcula.
3. **Administrador:** Acceso → Zonas del mapa.

El prototipo funcional completo es el propio MVP (ver el [manual de usuario](../04%20Documentacion%20tecnica/01%20Manual%20de%20usuario.md)).

---

## Criterios de diseño

| Criterio | Aplicación |
|---|---|
| Un rol, una pantalla de inicio | El planificador entra al dashboard; el conductor, directo a *Mi ruta de hoy* |
| Lenguaje de Lima (RES-07) | Segunda persona y frases cortas: "¡Vamos a la ruta!", "Hoy tu chamba son N entregas", "Ahora vas a…", "Se malogró el carro", "de ahí a tu jato"; iconos ✉ entrega, 🚚 vehículo, 🚦 tráfico |
| Iconos universales | 🚚 vehículo, 📍 parada, ⚠ alerta, ✔ entregado, 📷 foto, 🚦 tráfico, 🌫️ neblina |
| Colores con significado | Rojo para urgencia o congestión alta, ámbar para moderada, verde para fluida o completado |
| Celulares de gama baja (RES-06) | Botones grandes, una columna en el celular, mapa liviano (OpenStreetMap) |
| Accesibilidad (WCAG 2.1 AA) | Contraste, foco visible, etiquetas en todos los campos y mensajes anunciados al lector de pantalla |

## 1. Acceso

![Pantalla de acceso](prototipos/01-acceso.png)

Correo y contraseña con mensajes claros. Tras 3 intentos fallidos la cuenta se bloquea 15 minutos.

## 2. Dashboard del planificador (RF-05)

![Dashboard](prototipos/02-dashboard.png)

Mensaje principal "Has ahorrado S/ … en combustible hoy" y KPI del día: pedidos, rutas, km, CO₂ emitido y evitado, CO₂
por entrega, combustible ahorrado, entregas dentro de su ventana, ahorro frente a la ruta secuencial y árboles
equivalentes.

## 3. Pedidos (RF-02)

![Pedidos](prototipos/03-pedidos.png)

Registro con búsqueda de dirección o clic en el mapa (solo dentro de Lima Este), ventana horaria, peso y prioridad.

## 4. Rutas optimizadas en el mapa (RF-03, RF-04, RF-07)

![Rutas en el mapa](prototipos/04-rutas-mapa.png)

Resumen del plan (estado, rutas, km, CO₂, ahorro y tiempo de cálculo), rutas dibujadas por las calles con tramos
coloreados por congestión, rutas alternas más seguras en azul cuando un tramo pasaba por una zona de riesgo, zonas de
Lima con su leyenda y una tarjeta por vehículo con la secuencia de paradas. Abajo, el formulario para registrar un
incidente y re-optimizar.

## 5. Sostenibilidad (RF-06, RF-10)

![Sostenibilidad](prototipos/05-sostenibilidad.png)

Avance a cero neto, créditos de carbono, plan de compensación con proyectos de Lima y descarga del reporte PDF.

## 6. Zonas del mapa (RES-03, RES-09, RES-10, RES-11, RES-12)

![Zonas del mapa](prototipos/06-zonas.png)

El administrador dibuja una zona haciendo clic en el mapa, le pone nombre y tipo (restringida, riesgo, sensible, vía sin
pavimentar o neblina) y la guarda. El auditor la ve, pero no puede editarla.

## 7. Modo conductor en el celular (RNF-05, RNF-06)

| Siguiente entrega | Reportar un problema |
|---|---|
| ![Modo conductor](prototipos/07-modo-conductor.png) | ![Reportar problema](prototipos/08-conductor-reportar.png) |

La siguiente entrega aparece con dirección, referencia y alerta de tráfico, junto con los botones *Cómo llegar*, foto y
*Entregado*. Con *Reportar un problema en la ruta* el conductor elige tráfico, accidente, vía cerrada, neblina, zona
insegura o avería, y su ruta se recalcula.

## Flujo de navegación

```mermaid
flowchart LR
    L[Acceso] -->|PLANIFICADOR| D[Dashboard]
    L -->|CONDUCTOR| M[Mi ruta de hoy]
    L -->|ADMIN| D
    L -->|AUDITOR| D
    D --> P[Pedidos] & R[Rutas] & F[Flota] & C[Conductores] & CL[Clientes] & S[Sostenibilidad]
    D -->|ADMIN y AUDITOR| A[Administración: usuarios, parámetros, zonas, bitácora]
    R -->|incidente| R
    M -->|reportar| M
```

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Prototipos de alta fidelidad con datos de Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
