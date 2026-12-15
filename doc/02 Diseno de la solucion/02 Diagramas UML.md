[← Índice de documentación](../README.md)

# Diagramas UML

| Campo | Valor |
|---|---|
| Proyecto | EcoLogística Lima |
| Autor | Fernando Rodrigo Chaupis Espinoza |
| Versión | 1.1.0 |
| Fecha | 15/12/2026 |

Los diagramas están en Mermaid (GitHub los dibuja al abrir el archivo) y corresponden al código de `backend/app`.

---

## 1. Diagrama de casos de uso

```mermaid
flowchart LR
    PL([Planificador])
    CO([Conductor])
    AD([Administrador])
    AU([Auditor])
    subgraph S["Sistema EcoLogística Lima"]
        CU01((CU-01 Gestionar flota))
        CU02((CU-02 Gestionar pedidos))
        CU03((CU-03 Generar rutas optimizadas))
        CU04((CU-04 Ver rutas en el mapa))
        CU05((CU-05 Consultar dashboard))
        CU06((CU-06 Descargar reporte PDF))
        CU07((CU-07 Re-optimizar ante incidente))
        CU08((CU-08 Gestionar conductores))
        CU09((CU-09 Gestionar clientes))
        CU10((CU-10 Plan de compensación))
        CU11((CU-11 Ver mi ruta y marcar entregas))
        CU12((CU-12 Reportar problema en la ruta))
        CU13((CU-13 Dibujar zonas del mapa))
        CU14((CU-14 Configurar motor y regla de placa))
        CU15((CU-15 Gestionar usuarios))
        CU16((CU-16 Consultar bitácora))
        CU00((Iniciar sesión))
    end
    PL --- CU01 & CU02 & CU03 & CU04 & CU05 & CU06 & CU07 & CU08 & CU09 & CU10
    CO --- CU11 & CU12
    AD --- CU13 & CU14 & CU15 & CU16 & CU10
    AU --- CU05 & CU06 & CU16
    CU03 -. "«include»" .-> CU04
    CU12 -. "«include»" .-> CU07
    CU02 -. "«extend» cancelar pedido en ruta" .-> CU07
    CU01 & CU11 & CU13 -. "«include»" .-> CU00
```

El administrador hereda los casos de uso del planificador (puede hacer todo lo que hace este).

### Especificación de los casos de uso principales

**CU-03 Generar rutas optimizadas** (RF-03)

| Elemento | Detalle |
|---|---|
| Actor | Planificador |
| Precondición | Hay pedidos PENDIENTES, vehículos activos con conductor y la configuración del motor |
| Flujo básico | 1. El planificador pulsa *Generar rutas optimizadas*. 2. El sistema excluye los vehículos con placa restringida ese día y los que ya están en reparto. 3. Arma la instancia: pedidos con su ventana efectiva, zonas de Lima y punto de partida de cada conductor. 4. Ejecuta la Búsqueda Tabú hasta el límite de tiempo. 5. Simula las llegadas con la velocidad de hora punta e inserta los descansos. 6. Guarda rutas y paradas y marca los pedidos como PLANIFICADOS. 7. Muestra el mapa, el resumen y los pedidos sin asignar |
| Flujo alterno | 2a. No hay vehículos disponibles → mensaje "No hay vehículos disponibles" (HTTP 409) |
| Postcondición | Rutas en estado PLANIFICADA con su CO₂ y su línea base |

**CU-12 Reportar problema en la ruta** (RF-07, RES-09, RES-10)

| Elemento | Detalle |
|---|---|
| Actor | Conductor |
| Precondición | El conductor tiene una ruta del día con paradas pendientes y hay señal |
| Flujo básico | 1. Abre *Reportar un problema en la ruta*. 2. Elige el problema (tráfico, accidente, vía cerrada, neblina, zona insegura o avería) y confirma. 3. El sistema verifica que la ruta sea suya. 4. Registra el incidente con la hora de Lima. 5. Re-optimiza las paradas pendientes desde la última entrega (o las reparte entre otros vehículos si es avería). 6. El conductor ve el nuevo orden |
| Flujo alterno | 3a. La ruta no es suya → 404. 1a. Sin señal → mensaje "llama al planificador" |

**CU-11 Ver mi ruta y marcar entregas** (RNF-05, RNF-06)

| Elemento | Detalle |
|---|---|
| Actor | Conductor |
| Flujo básico | 1. Ve la siguiente entrega con dirección, referencia y alertas. 2. Pulsa *Cómo llegar*. 3. Toma una foto (opcional). 4. Pulsa *Entregado* y ve la confirmación |
| Flujo alterno | Sin señal: la entrega se guarda en el celular y se envía al volver la conexión |

## 2. Diagrama de clases

### 2.1 Dominio (persistencia)

```mermaid
classDiagram
    class Usuario {
        +int id
        +str correo
        +str nombre
        +str password_hash
        +str rol
        +bool activo
        +int intentos_fallidos
        +datetime bloqueado_hasta
    }
    class Vehiculo {
        +int id
        +str placa
        +str tipo
        +float capacidad_kg
        +float volumen_m3
        +str combustible
        +float rendimiento
        +float factor_emision_kg_km
        +int anio_fabricacion
        +float valor_adquisicion_soles
        +float seguro_anual_soles
        +antiguedad() int
        +restringido_en_centro() bool
    }
    class Conductor {
        +int id
        +str nombre
        +str dni
        +str licencia
        +str categoria_licencia
        +int anios_experiencia
        +str disponible_desde
        +str disponible_hasta
        +int jornada_max_min
        +float partida_lat
        +float partida_lng
    }
    class Cliente {
        +int id
        +str nombre
        +str direccion
        +str distrito
        +str punto_referencia
        +str restricciones_acceso
        +str hora_desde
        +str hora_hasta
        +str dias_atencion
        +float lat
        +float lng
    }
    class Pedido {
        +int id
        +str codigo
        +str direccion
        +str punto_referencia
        +float lat
        +float lng
        +float peso_kg
        +float volumen_m3
        +str ventana_inicio
        +str ventana_fin
        +str prioridad
        +str tipo_producto
        +str estado
    }
    class Ruta {
        +int id
        +date fecha
        +str hora_inicio
        +str hora_fin
        +float distancia_km
        +int duracion_min
        +float co2_kg
        +int descanso_min
        +float distancia_base_km
        +float co2_base_kg
        +str estado
    }
    class Parada {
        +int orden
        +str hora_llegada
        +float distancia_tramo_km
        +int tiempo_tramo_min
        +str congestion
        +bool fuera_ventana
        +str estado
    }
    class Entrega {
        +datetime entregada_en
        +str foto_tipo
        +bytes foto
    }
    class Incidente {
        +str tipo
        +str hora
        +int demora_min
        +str descripcion
    }
    class Zona {
        +str nombre
        +str tipo
        +list poligono
        +bool activa
    }
    class Configuracion {
        +float velocidad_kmh
        +float velocidad_punta_kmh
        +float factor_vial
        +float peso_co2
        +int limite_segundos
        +float precio_diesel_galon
        +float costo_mantenimiento_km
        +str digitos_placa_restringidos
    }
    class Compensacion {
        +date fecha
        +str accion
        +float co2_kg
        +float costo_soles
    }
    class Auditoria {
        +datetime fecha
        +str correo
        +str accion
        +str recurso
        +int estado_http
    }
    Usuario "1" -- "0..1" Conductor : cuenta
    Conductor "*" --> "0..1" Vehiculo : asignado
    Cliente "1" -- "*" Pedido : solicita
    Ruta "*" --> "1" Vehiculo
    Ruta "*" --> "0..1" Conductor
    Ruta "1" *-- "*" Parada : contiene
    Parada "*" --> "1" Pedido
    Parada "1" *-- "0..1" Entrega
    Ruta "1" -- "*" Incidente : origen
    Incidente "*" --> "0..1" Ruta : ruta_nueva
    Ruta "*" --> "0..1" Ruta : ruta_origen
```

### 2.2 Motor de optimización (`app/optimization/vrptw.py`)

```mermaid
classDiagram
    class Instancia {
        +tuple deposito
        +list~PedidoNodo~ pedidos
        +list~VehiculoRecurso~ vehiculos
        +float velocidad_kmh
        +float velocidad_punta_kmh
        +float factor_vial
        +float peso_co2
        +tuple origen
        +list zonas_riesgo
        +list zonas_sensibles
        +list zonas_neblina
        +bool invierno
        +int peso_tiempo
        +int penalidad_tardanza_min
    }
    class PedidoNodo {
        +int id
        +float lat
        +float lng
        +float peso_kg
        +int ventana_inicio
        +int ventana_fin
        +int prioridad
        +bool perecedero
        +bool en_zona_restringida
        +bool en_via_no_pavimentada
    }
    class VehiculoRecurso {
        +int id
        +float capacidad_kg
        +float emision_kg_km
        +int inicio_min
        +int jornada_max_min
        +bool puede_entrar_centro
        +puede_via_no_pavimentada() bool
    }
    class Plan {
        +str estado
        +list~RutaPlan~ rutas
        +list~int~ no_asignados
        +float distancia_total_km
        +float co2_total_kg
    }
    class RutaPlan {
        +int vehiculo_id
        +list~ParadaPlan~ paradas
        +float distancia_km
        +int descanso_min
    }
    class ParadaPlan {
        +int pedido_id
        +int llegada_min
        +str congestion
        +bool fuera_ventana
    }
    class vrptw {
        <<módulo>>
        +resolver(Instancia, limite_segundos) Plan
        +velocidad_media_kmh(inicio, duracion, inst) float
        -_multiplicadores(puntos, zonas, valor)
        -_simular(nodos, inicio, inst, dist, offset, niebla)
    }
    class _Modelo {
        <<OR-Tools + Búsqueda Tabú>>
        +resolver(limite_segundos, recortes) rutas, no_asignados
    }
    class trazado {
        <<servicio>>
        +trazar(puntos, zonas_riesgo) dict
        -_alterna_segura(a, b, metros, zonas)
    }
    class planificacion {
        <<servicio>>
        +planificar(db, fecha) Resultado
        +reoptimizar(db, ruta_id, tipo, hora, demora, completados) Resultado
        -_flota_disponible(db, fecha)
        -_instancia(db, pedidos, fecha, recursos)
    }
    Instancia o-- PedidoNodo
    Instancia o-- VehiculoRecurso
    Plan o-- RutaPlan
    RutaPlan o-- ParadaPlan
    vrptw ..> Instancia : usa
    vrptw ..> Plan : crea
    vrptw *-- _Modelo : resuelve y repara la jornada
    planificacion ..> vrptw : llama
```

## 3. Diagramas de secuencia

### 3.1 Generar rutas optimizadas (CU-03)

```mermaid
sequenceDiagram
    actor P as Planificador
    participant UI as SPA (Rutas)
    participant API as API /rutas/optimizar
    participant S as servicio planificacion
    participant M as motor vrptw
    participant DB as PostgreSQL
    participant OSRM as OSRM (OpenStreetMap)
    P->>UI: Generar rutas optimizadas
    UI->>API: POST /api/rutas/optimizar (JWT)
    API->>API: verificar rol PLANIFICADOR o ADMIN
    API->>S: planificar(fecha)
    S->>DB: pedidos PENDIENTES, configuración, zonas
    S->>S: excluir placas restringidas del día y vehículos en reparto
    S->>M: resolver(Instancia, límite)
    M->>M: matriz de distancias y multiplicadores (riesgo, sensible, neblina)
    M->>M: solución inicial + Búsqueda Tabú (70 % del límite)
    M->>M: simular llegadas con hora punta e insertar descansos
    opt una ruta supera la jornada
        M->>M: recortar el tope de ese vehículo y volver a resolver (máx. 2)
    end
    M->>M: salida justo a tiempo para la primera ventana
    M-->>S: Plan (rutas, sin asignar)
    S->>DB: guardar Ruta, Parada y estado de pedidos
    S-->>API: Resultado
    API-->>UI: 200 {rutas, ahorro, tiempo_calculo_ms}
    UI->>API: GET /api/rutas/{id}/trazado (por cada ruta)
    API->>OSRM: tramos por calles (y alternativas si cruzan una zona de riesgo)
    API-->>UI: tramos NORMAL / ALTERNA_SEGURA / CRUZA_RIESGO
    UI-->>P: mapa por calles con tramos por congestión, zonas y rutas alternas más seguras
```

### 3.2 Reporte del conductor y re-optimización (CU-12)

```mermaid
sequenceDiagram
    actor C as Conductor
    participant UI as SPA (Mi ruta)
    participant API as API /rutas/mias/{id}/reporte
    participant S as servicio planificacion
    participant M as motor vrptw
    participant DB as PostgreSQL
    C->>UI: Reportar problema → Zona insegura
    UI->>C: ¿Avisar y recalcular tu ruta?
    C->>UI: Aceptar
    UI->>API: POST {tipo: INSEGURIDAD, demora_min: 5}
    API->>DB: ¿la ruta pertenece al conductor?
    alt no es su ruta
        API-->>UI: 404
    else es su ruta
        API->>S: reoptimizar(ruta, tipo, hora de Lima)
        S->>DB: registrar Incidente
        S->>S: paradas pendientes desde la última entrega
        S->>M: resolver(Instancia, 10 s)
        M-->>S: Plan
        S->>DB: ruta original REOPTIMIZADA, ruta nueva con su origen
        API-->>UI: 200 Resultado
        UI->>API: GET /api/rutas/mias
        UI-->>C: "Recalculamos tu ruta. Sigue el nuevo orden."
    end
```

### 3.3 Entrega sin conexión (RNF-06)

```mermaid
sequenceDiagram
    actor C as Conductor
    participant UI as SPA (Mi ruta)
    participant L as Almacenamiento del celular
    participant API as API
    C->>UI: Entregado a Bodega El Ahorro
    UI->>API: PATCH /paradas/{id}/entregada
    API--xUI: sin red
    UI->>L: guardar entrega pendiente (y foto)
    UI-->>C: "Se enviará al volver la señal"
    Note over UI: reintento cada 15 s o al evento online
    UI->>API: PATCH /paradas/{id}/entregada
    API-->>UI: 200
    UI->>L: quitar pendiente
```

---

## Historial de control de cambios

| Versión | Fecha | Autor | Descripción |
|---|---|---|---|
| 1.0.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Casos de uso, clases y secuencias del sistema para Lima |
| 1.1.0 | 15/12/2026 | Fernando Rodrigo Chaupis Espinoza | Motor con tiempo en la función objetivo, reparación de jornada y trazado por calles con rutas alternas seguras |

[← Índice de documentación](../README.md)
