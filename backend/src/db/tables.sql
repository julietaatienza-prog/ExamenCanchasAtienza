-- Tablas del examen. No hace falta ejecutarlo: el backend las crea solo al arrancar.
-- Queda como referencia de cómo está armada la base.

CREATE TABLE canchas (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    tipo VARCHAR(20) NOT NULL,            -- 'futbol5' o 'futbol7'
    precio_hora NUMERIC(10, 2) NOT NULL,
    techada BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    telefono VARCHAR(30) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE reservas (
    id SERIAL PRIMARY KEY,
    cancha_id INTEGER NOT NULL REFERENCES canchas(id),
    cliente_id INTEGER NOT NULL REFERENCES clientes(id),
    fecha DATE NOT NULL,
    hora_inicio INTEGER NOT NULL,          -- 9 a 23
    duracion_horas INTEGER NOT NULL,       -- 1 o 2
    precio_total NUMERIC(10, 2) NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'confirmada',   -- 'confirmada' o 'cancelada'
    reintegro NUMERIC(10, 2),              -- solo si se canceló
    creada_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
