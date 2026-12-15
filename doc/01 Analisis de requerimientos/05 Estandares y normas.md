[← Índice de documentación](../README.md)

# Estándares y normas aplicados

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

---

| Estándar | Aplicación en el proyecto | Justificación para Lima | Evidencia |
|---|---|---|---|
| **W3C** (HTML, CSS, JS) | HTML5 semántico con `lang="es-PE"`, `viewport` para celular, formularios con `label`, CSS sin prefijos propietarios, JavaScript empaquetado y minificado por Vite | Muchos usuarios en Lima usan celulares de gama baja y navegadores antiguos: las pruebas E2E corren en Chromium, Firefox y WebKit | E2E en 3 motores de navegador (`playwright.config.ts`), `npm run lint` sin errores |
| **ISO/IEC 25010** | Evaluación de las 8 características (tabla de abajo) | Conexiones inestables en SJL: fiabilidad y eficiencia son críticas | [Plan de pruebas](../05%20Pruebas/01%20Plan%20de%20pruebas.md) |
| **OWASP Top 10** | Controles A01-A09 y CSRF | Protege datos de clientes y conductores (Ley N.º 29733) | [RNF-02](03%20Requerimientos%20no%20funcionales.md#rnf-02-seguridad-owasp-top-10-y-ley-n-29733) |
| **Green Software** | Menos datos transferidos (GZip, ETag, paginación, polígonos simplificados), consultas sin N+1, el motor corta en un límite de tiempo, servidor que se apaga sin uso | Reduce la huella del propio sistema y el consumo de datos móviles de los conductores | `test_api.py::test_gzip_y_etag`; en la versión base, la compresión bajó el login de 242 795 B a 68 156 B (-71,9 %) |
| **WCAG 2.1 AA** | Contraste, teclado, nombres accesibles, mensajes anunciados, texto grande en el modo conductor | Conductores con discapacidad visual o motriz y personas que no saben usar mapas | `accesibilidad.spec.ts` (axe-core), pruebas por rol |
| **ISO 14083** | CO₂ por vehículo-km = factor del combustible ÷ rendimiento; CO₂ por ruta y por periodo; línea base contra la ruta secuencial; reporte PDF | Medir la flota (≈ 3,5 t/mes) y fijar metas alineadas a las NDC del Perú | `emisiones.py`, `test_consigna.py::test_sostenibilidad_creditos_y_meta` |

## ISO/IEC 25010 por característica

| Característica | Cómo se atiende | Medición |
|---|---|---|
| Adecuación funcional | RF-01 a RF-10 implementados | 99 pruebas de backend, 108 de frontend, 28 E2E |
| Eficiencia de desempeño | Límite de tiempo del motor, compresión, paginación | 150 pedidos en 29,4 s; re-optimización en 9,2 s; listados < 500 ms |
| Compatibilidad | API REST con OpenAPI; navegadores Chromium, Firefox y WebKit | `openapi.json`, E2E en 3 navegadores |
| Usabilidad | Modo conductor, mensajes en lenguaje sencillo, accesibilidad | SUS 84,5 en la versión base; axe sin infracciones graves |
| Fiabilidad | Modo sin conexión, mensajes ante caídas, reintentos | `disponibilidad.spec.ts`, pruebas de modo sin conexión |
| Seguridad | Roles, bcrypt, JWT, bloqueo, bitácora, validación | `test_auth.py`, `test_consigna.py::test_auditoria_registra_y_exporta_csv` |
| Mantenibilidad | Capas separadas (API, servicios, motor puro), tipado, lint (ruff, ESLint), CI | `ruff`, `eslint`, GitHub Actions |
| Portabilidad | Docker Compose, Dev Container, variables de entorno | `docker-compose.yml`, `.devcontainer/` |

## Huella de carbono según ISO 14083

1. **Alcance:** emisiones del transporte de la flota propia (tanque a rueda), por vehículo y por ruta.
2. **Cálculo:** `CO₂ (kg) = distancia (km) × factor del combustible (kg/unidad) ÷ rendimiento (km/unidad)`. Factores de
   referencia IPCC 2006 / MINAM: diésel 2,68 kg/L, gasolina 2,31 kg/L, GLP 1,51 kg/L, GNV 1,93 kg/m³, electricidad
   0,20 kg/kWh (red peruana, aproximado).
3. **Línea base:** la misma ruta con las paradas en el orden en que se registraron; el ahorro es la diferencia.
4. **Reporte:** dashboard diario y PDF por rango de fechas con CO₂ por ruta, créditos de carbono y avance a cero neto.
5. **Meta:** operación carbono neutral en 3 años (RES-02), compensando el CO₂ restante con reforestación en Lima.

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Estándares aplicados y su justificación para Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Tiempo y hora punta en la función objetivo, salida justo a tiempo, sueldos en el costo del ciclo de vida, trazado por calles con rutas alternas seguras, numeración alineada a la consigna y prototipo interactivo |

[← Índice de documentación](../README.md)
