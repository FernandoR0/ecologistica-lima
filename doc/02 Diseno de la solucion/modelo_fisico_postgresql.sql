-- Modelo físico de EcoLogística Lima para PostgreSQL 16 (generado desde backend/app/models.py)

CREATE TABLE auditoria (
	id SERIAL NOT NULL, 
	fecha TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	usuario_id INTEGER, 
	correo VARCHAR(120), 
	accion VARCHAR(10) NOT NULL, 
	recurso VARCHAR(200) NOT NULL, 
	estado_http INTEGER NOT NULL, 
	PRIMARY KEY (id)
);

CREATE INDEX ix_auditoria_correo ON auditoria (correo);

CREATE INDEX ix_auditoria_fecha ON auditoria (fecha);

CREATE INDEX ix_auditoria_usuario_id ON auditoria (usuario_id);

CREATE TABLE clientes (
	id SERIAL NOT NULL, 
	nombre VARCHAR(150) NOT NULL, 
	telefono VARCHAR(15), 
	direccion VARCHAR(200) NOT NULL, 
	distrito VARCHAR(40) NOT NULL, 
	punto_referencia VARCHAR(200), 
	restricciones_acceso VARCHAR(200), 
	hora_desde VARCHAR(5) NOT NULL, 
	hora_hasta VARCHAR(5) NOT NULL, 
	dias_atencion VARCHAR(30) NOT NULL, 
	lat FLOAT NOT NULL, 
	lng FLOAT NOT NULL, 
	activo BOOLEAN NOT NULL, 
	PRIMARY KEY (id)
);

CREATE INDEX ix_clientes_nombre ON clientes (nombre);

CREATE TABLE configuracion (
	id SERIAL NOT NULL, 
	velocidad_kmh FLOAT NOT NULL, 
	velocidad_punta_kmh FLOAT NOT NULL, 
	factor_vial FLOAT NOT NULL, 
	peso_co2 FLOAT NOT NULL, 
	servicio_min INTEGER NOT NULL, 
	limite_segundos INTEGER NOT NULL, 
	precio_diesel_galon FLOAT NOT NULL, 
	costo_mantenimiento_km FLOAT NOT NULL, 
	digitos_placa_restringidos VARCHAR(60) NOT NULL, 
	actualizado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE respuestas_sus (
	id SERIAL NOT NULL, 
	codigo_participante VARCHAR(10) NOT NULL, 
	perfil VARCHAR(60) NOT NULL, 
	respuestas JSON NOT NULL, 
	tareas_completadas INTEGER NOT NULL, 
	comentario VARCHAR(500), 
	creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (codigo_participante)
);

CREATE TABLE usuarios (
	id SERIAL NOT NULL, 
	correo VARCHAR(120) NOT NULL, 
	nombre VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(100) NOT NULL, 
	rol VARCHAR(20) NOT NULL, 
	activo BOOLEAN NOT NULL, 
	intentos_fallidos INTEGER NOT NULL, 
	bloqueado_hasta TIMESTAMP WITHOUT TIME ZONE, 
	creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_usuarios_correo ON usuarios (correo);

CREATE TABLE vehiculos (
	id SERIAL NOT NULL, 
	placa VARCHAR(10) NOT NULL, 
	tipo VARCHAR(12) NOT NULL, 
	capacidad_kg FLOAT NOT NULL, 
	volumen_m3 FLOAT NOT NULL, 
	combustible VARCHAR(12) NOT NULL, 
	rendimiento FLOAT NOT NULL, 
	factor_emision_kg_km FLOAT NOT NULL, 
	anio_fabricacion INTEGER NOT NULL, 
	valor_adquisicion_soles FLOAT NOT NULL, 
	seguro_anual_soles FLOAT NOT NULL, 
	activo BOOLEAN NOT NULL, 
	creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX ix_vehiculos_placa ON vehiculos (placa);

CREATE TABLE zonas (
	id SERIAL NOT NULL, 
	nombre VARCHAR(100) NOT NULL, 
	tipo VARCHAR(16) NOT NULL, 
	poligono JSON NOT NULL, 
	activa BOOLEAN NOT NULL, 
	PRIMARY KEY (id)
);

CREATE INDEX ix_zonas_tipo ON zonas (tipo);

CREATE TABLE compensaciones (
	id SERIAL NOT NULL, 
	fecha DATE NOT NULL, 
	accion VARCHAR(20) NOT NULL, 
	proveedor VARCHAR(150), 
	co2_kg FLOAT NOT NULL, 
	costo_soles FLOAT NOT NULL, 
	usuario_id INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);

CREATE TABLE conductores (
	id SERIAL NOT NULL, 
	nombre VARCHAR(120) NOT NULL, 
	dni VARCHAR(8) NOT NULL, 
	licencia VARCHAR(20) NOT NULL, 
	categoria_licencia VARCHAR(6) NOT NULL, 
	anios_experiencia INTEGER NOT NULL, 
	telefono VARCHAR(15), 
	disponible_desde VARCHAR(5) NOT NULL, 
	disponible_hasta VARCHAR(5) NOT NULL, 
	jornada_max_min INTEGER NOT NULL, 
	vehiculo_id INTEGER, 
	usuario_id INTEGER, 
	partida_lat FLOAT, 
	partida_lng FLOAT, 
	activo BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (dni), 
	FOREIGN KEY(vehiculo_id) REFERENCES vehiculos (id), 
	UNIQUE (usuario_id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);

CREATE INDEX ix_conductores_vehiculo_id ON conductores (vehiculo_id);

CREATE TABLE pedidos (
	id SERIAL NOT NULL, 
	codigo VARCHAR(20) NOT NULL, 
	cliente_id INTEGER NOT NULL, 
	direccion VARCHAR(200) NOT NULL, 
	punto_referencia VARCHAR(200), 
	lat FLOAT NOT NULL, 
	lng FLOAT NOT NULL, 
	peso_kg FLOAT NOT NULL, 
	volumen_m3 FLOAT NOT NULL, 
	ventana_inicio VARCHAR(5) NOT NULL, 
	ventana_fin VARCHAR(5) NOT NULL, 
	prioridad VARCHAR(10) NOT NULL, 
	tipo_producto VARCHAR(15) NOT NULL, 
	estado VARCHAR(12) NOT NULL, 
	creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(cliente_id) REFERENCES clientes (id)
);

CREATE INDEX ix_pedidos_cliente_id ON pedidos (cliente_id);

CREATE UNIQUE INDEX ix_pedidos_codigo ON pedidos (codigo);

CREATE INDEX ix_pedidos_estado ON pedidos (estado);

CREATE TABLE rutas (
	id SERIAL NOT NULL, 
	fecha DATE NOT NULL, 
	vehiculo_id INTEGER NOT NULL, 
	conductor_id INTEGER, 
	hora_inicio VARCHAR(5) NOT NULL, 
	hora_fin VARCHAR(5) NOT NULL, 
	distancia_km FLOAT NOT NULL, 
	duracion_min INTEGER NOT NULL, 
	co2_kg FLOAT NOT NULL, 
	descanso_min INTEGER NOT NULL, 
	distancia_base_km FLOAT NOT NULL, 
	co2_base_kg FLOAT NOT NULL, 
	estado VARCHAR(12) NOT NULL, 
	ruta_origen_id INTEGER, 
	partida_lat FLOAT, 
	partida_lng FLOAT, 
	creada_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(vehiculo_id) REFERENCES vehiculos (id), 
	FOREIGN KEY(conductor_id) REFERENCES conductores (id), 
	FOREIGN KEY(ruta_origen_id) REFERENCES rutas (id)
);

CREATE INDEX ix_rutas_conductor_id ON rutas (conductor_id);

CREATE INDEX ix_rutas_estado ON rutas (estado);

CREATE INDEX ix_rutas_fecha ON rutas (fecha);

CREATE INDEX ix_rutas_vehiculo_id ON rutas (vehiculo_id);

CREATE TABLE incidentes (
	id SERIAL NOT NULL, 
	ruta_id INTEGER NOT NULL, 
	ruta_nueva_id INTEGER, 
	tipo VARCHAR(16) NOT NULL, 
	hora VARCHAR(5) NOT NULL, 
	demora_min INTEGER NOT NULL, 
	pedido_id INTEGER, 
	descripcion VARCHAR(250), 
	usuario_id INTEGER, 
	creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(ruta_id) REFERENCES rutas (id), 
	FOREIGN KEY(ruta_nueva_id) REFERENCES rutas (id), 
	FOREIGN KEY(pedido_id) REFERENCES pedidos (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);

CREATE INDEX ix_incidentes_ruta_id ON incidentes (ruta_id);

CREATE TABLE paradas (
	id SERIAL NOT NULL, 
	ruta_id INTEGER NOT NULL, 
	pedido_id INTEGER NOT NULL, 
	orden INTEGER NOT NULL, 
	hora_llegada VARCHAR(5) NOT NULL, 
	distancia_tramo_km FLOAT NOT NULL, 
	tiempo_tramo_min INTEGER NOT NULL, 
	congestion VARCHAR(8) NOT NULL, 
	fuera_ventana BOOLEAN NOT NULL, 
	estado VARCHAR(12) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(ruta_id) REFERENCES rutas (id), 
	FOREIGN KEY(pedido_id) REFERENCES pedidos (id)
);

CREATE INDEX ix_paradas_pedido_id ON paradas (pedido_id);

CREATE INDEX ix_paradas_ruta_id ON paradas (ruta_id);

CREATE TABLE entregas (
	id SERIAL NOT NULL, 
	parada_id INTEGER NOT NULL, 
	usuario_id INTEGER, 
	entregada_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	foto_tipo VARCHAR(20), 
	foto BYTEA, 
	PRIMARY KEY (id), 
	FOREIGN KEY(parada_id) REFERENCES paradas (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);

CREATE UNIQUE INDEX ix_entregas_parada_id ON entregas (parada_id);
