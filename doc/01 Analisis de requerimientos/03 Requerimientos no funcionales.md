[← Índice de documentación](../README.md)

# Requerimientos no funcionales (RNF-01 a RNF-07)

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.0.0 |
| Fecha | 15/12/2026 |

---

## RNF-01 Rendimiento

**Requisito.** Solución válida en ≤ 45 s para 150 pedidos y 15 vehículos. Re-optimización en < 30 s, porque en Lima el
tráfico cambia de golpe en hora punta (7:00-9:00 y 17:00-20:00).

| CA | Criterio | Resultado medido |
|---|---|---|
| CA-RNF01.1 | 150 pedidos / 15 vehículos en ≤ 45 s (5 corridas) | Máximo 30,7 s, P95 30,7 s, 0 pedidos sin asignar |
| CA-RNF01.2 | Re-optimización de 100 pedidos / 14 vehículos en < 30 s | Máximo 10,2 s, 0 sin asignar |
| CA-RNF01.3 | Las APIs de listados responden en < 500 ms | E2E `rendimiento.spec.ts` aprobado |

Cómo se logra: el motor corta la búsqueda en un límite configurable (30 s en la planificación, 10 s en la
re-optimización) y devuelve la mejor solución encontrada; la matriz de distancias se calcula una sola vez. Detalle en
[Resultados de rendimiento](../05%20Pruebas/04%20Resultados%20de%20rendimiento.md).

## RNF-02 Seguridad (OWASP Top 10 y Ley N.º 29733)

| Riesgo | Control implementado |
|---|---|
| A01 Control de acceso | Cuatro roles (ADMIN, PLANIFICADOR, CONDUCTOR, AUDITOR) verificados en cada endpoint; el conductor solo ve y reporta sobre su propia ruta |
| A02 Fallas criptográficas | Contraseñas con bcrypt (costo 12); JWT HS256 con expiración de 8 h; HTTPS en el despliegue |
| A03 Inyección (SQL, XSS) | Consultas por ORM (SQLAlchemy) con parámetros; validación estricta con Pydantic (rangos, patrones de DNI, teléfono, placa y hora); React escapa el contenido |
| A04 Diseño inseguro | Reglas de negocio en el servidor (capacidad, licencia, ventanas); el cliente no decide permisos |
| A05 Configuración | Cabeceras `X-Content-Type-Options: nosniff` y `X-Frame-Options: DENY`; CORS limitado al dominio del frontend; aviso si el secreto JWT es el de desarrollo |
| A07 Autenticación | Bloqueo de 15 minutos tras 3 intentos fallidos, guardado en la base para que funcione con varias réplicas |
| A09 Registro y monitoreo | Bitácora de auditoría de cada operación e intento de acceso, exportable a CSV |
| CSRF | La API no usa cookies: el token va en la cabecera `Authorization`, por lo que un sitio externo no puede enviar peticiones autenticadas |

**Ley N.º 29733.** Solo se guardan los datos necesarios para la operación (nombre, DNI, licencia, teléfono y horario
del conductor; datos de contacto y entrega del cliente). No se guardan datos de salud. El conductor solo accede a su
ruta del día. Al cerrar sesión en el celular se borran los datos guardados localmente.

## RNF-03 Accesibilidad (WCAG 2.1 AA)

| Criterio | Implementación | Verificación |
|---|---|---|
| Contraste 4.5:1 | Paleta de alto contraste; el modo conductor usa texto grande | axe-core en E2E `accesibilidad.spec.ts` |
| Uso con teclado | Todo es operable con teclado; las coordenadas se pueden escribir en lugar de tocar el mapa | `gestion.test.tsx` |
| Nombres accesibles | Formularios con `label`, mapas con `role="region"` y `aria-label`, mensajes con `role="alert"` y `role="status"` | Pruebas con Testing Library por rol |
| Personas que no usan mapas | Botón "Cómo llegar" que abre la navegación del celular; dirección y punto de referencia en texto | Modo conductor |

## RNF-04 Escalabilidad (1 000 pedidos diarios, 50 vehículos)

- La API es **sin estado** (JWT, sin sesiones en memoria) y el bloqueo de cuentas se guarda en PostgreSQL, por lo que
  se pueden levantar varias réplicas detrás de un balanceador.
- El frontend es estático y se sirve desde una CDN.
- Para 1 000 pedidos y 50 vehículos el plan se **divide por distrito** (SJL, El Agustino, Santa Anita, Ate y los
  distritos de expansión: Los Olivos, Comas, Independencia) y cada partición se resuelve en paralelo en un trabajador
  distinto. Con ≈ 150-250 pedidos por partición, cada una queda dentro del tamaño probado en RNF-01.
- Las consultas de rutas cargan paradas, pedidos, vehículo y conductor en pocas consultas (sin el problema N+1) y las
  respuestas se comprimen con GZip.

Estado: el diseño está descrito en [Arquitectura](../02%20Diseno%20de%20la%20solucion/01%20Arquitectura.md). La
partición por distrito no está implementada en el MVP; se probó hasta 150 pedidos y 15 vehículos.

## RNF-05 Usabilidad (modo conductor)

El conductor entra a **Mi ruta**, una vista simplificada que muestra solo su ruta del día: la siguiente entrega con
dirección, referencia y hora, las alertas de tráfico y tres botones grandes: *Cómo llegar*, *Tomar foto* y
*Entregado*. También puede **reportar un problema** (tráfico, accidente, vía cerrada, neblina, zona insegura o avería).
Usa iconos universales (🚚 vehículo, 📍 dirección, ⚠ alerta, ✔ completado) y colores de advertencia (rojo para
urgencia, verde para completado).

La versión anterior del sistema pasó una prueba SUS con 5 participantes (promedio 84,5, grado A+; perfil conductor
93,8). El instrumento sigue
disponible en la aplicación (*Encuesta SUS*) para repetirla con conductores de Lima.

## RNF-06 Disponibilidad (99,5 % de 5:00 a 22:00)

- Plan de contingencia ante cortes de luz o señal en SJL: la aplicación del conductor usa un *service worker* que
  guarda la aplicación y la ruta en el celular. Sin señal se sigue viendo la ruta y marcando entregas (con foto); se
  envían solas al volver la conexión.
- La API expone `/api/health` para el monitoreo; las pruebas de disponibilidad (`disponibilidad.spec.ts`) verifican
  10 sondeos seguidos y los mensajes ante caídas (503) o pérdida de red.
- Para el 99,5 % en producción se requiere un plan de hosting pagado sin suspensión por inactividad y al menos dos
  réplicas de la API (ver la factibilidad).

## RNF-07 Documentación

Toda la documentación está en `/doc`: contexto de Lima, requisitos, factibilidad, arquitectura, UML, base de datos,
prototipos, manuales de usuario y de administrador, API (OpenAPI), documentación del código, pruebas y presentación.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Requisitos no funcionales con criterios y resultados medidos |

[← Índice de documentación](../README.md)
