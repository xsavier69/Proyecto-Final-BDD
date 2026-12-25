-- MASS GYM - Creación de tablas (PostgreSQL)
-- Ejecutar dentro de la base de datos mass_gym

CREATE TABLE socio (
    id_socio        SERIAL PRIMARY KEY,
    identificacion  VARCHAR(13) NOT NULL UNIQUE,
    nombres         VARCHAR(60) NOT NULL,
    apellidos       VARCHAR(60) NOT NULL,
    telefono        VARCHAR(15),
    correo          VARCHAR(100),
    fecha_registro  DATE NOT NULL DEFAULT CURRENT_DATE,
    estado          VARCHAR(10) NOT NULL DEFAULT 'Activo'
                    CHECK (estado IN ('Activo', 'Inactivo'))
);

CREATE TABLE plan_membresia (
    id_plan        SERIAL PRIMARY KEY,
    nombre         VARCHAR(30) NOT NULL UNIQUE,
    duracion_dias  INT NOT NULL CHECK (duracion_dias > 0),
    precio_base    NUMERIC(8,2) NOT NULL CHECK (precio_base >= 0),
    activo         BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE membresia (
    id_membresia  SERIAL PRIMARY KEY,
    id_socio      INT NOT NULL REFERENCES socio,
    id_plan       INT NOT NULL REFERENCES plan_membresia,
    fecha_inicio  DATE NOT NULL DEFAULT CURRENT_DATE,
    fecha_fin     DATE NOT NULL,          -- último día en que puede entrar
    estado        VARCHAR(10) NOT NULL DEFAULT 'Activa'
                  CHECK (estado IN ('Activa', 'Vencida', 'Cancelada')),
    CHECK (fecha_fin >= fecha_inicio)
);

CREATE TABLE pago (
    id_pago       SERIAL PRIMARY KEY,
    id_membresia  INT NOT NULL REFERENCES membresia,
    fecha_pago    DATE NOT NULL DEFAULT CURRENT_DATE,
    monto         NUMERIC(8,2) NOT NULL CHECK (monto > 0),
    metodo_pago   VARCHAR(15) NOT NULL
                  CHECK (metodo_pago IN ('Efectivo', 'Tarjeta', 'Transferencia')),
    referencia    VARCHAR(50)
);

CREATE TABLE asistencia (
    id_asistencia       SERIAL PRIMARY KEY,
    id_socio            INT NOT NULL REFERENCES socio,
    fecha_hora_entrada  TIMESTAMP NOT NULL DEFAULT LOCALTIMESTAMP(0),
    observacion         VARCHAR(150)
);

CREATE TABLE entrenador (
    id_entrenador   SERIAL PRIMARY KEY,
    identificacion  VARCHAR(13) NOT NULL UNIQUE,
    nombres         VARCHAR(60) NOT NULL,
    apellidos       VARCHAR(60) NOT NULL,
    especialidad    VARCHAR(50),
    telefono        VARCHAR(15),
    activo          BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE clase (
    id_clase       SERIAL PRIMARY KEY,
    id_entrenador  INT NOT NULL REFERENCES entrenador,
    nombre         VARCHAR(50) NOT NULL,
    dia_semana     VARCHAR(10) NOT NULL
                   CHECK (dia_semana IN ('Lunes', 'Martes', 'Miércoles', 'Jueves',
                                         'Viernes', 'Sábado', 'Domingo')),
    hora_inicio    TIME NOT NULL,
    hora_fin       TIME NOT NULL,
    cupo_maximo    INT NOT NULL CHECK (cupo_maximo > 0),
    CHECK (hora_fin > hora_inicio)
);

CREATE TABLE inscripcion_clase (
    id_inscripcion     SERIAL PRIMARY KEY,
    id_socio           INT NOT NULL REFERENCES socio,
    id_clase           INT NOT NULL REFERENCES clase,
    fecha_inscripcion  DATE NOT NULL DEFAULT CURRENT_DATE,
    estado             VARCHAR(10) NOT NULL DEFAULT 'Inscrito'
                       CHECK (estado IN ('Inscrito', 'Cancelado')),
    UNIQUE (id_socio, id_clase)
);

CREATE TABLE rutina (
    id_rutina       SERIAL PRIMARY KEY,
    id_entrenador   INT NOT NULL REFERENCES entrenador,
    id_socio        INT REFERENCES socio,   -- opcional: rutina general si es NULL
    nombre          VARCHAR(60) NOT NULL,
    objetivo        VARCHAR(100),
    nivel           VARCHAR(12) NOT NULL
                    CHECK (nivel IN ('Principiante', 'Intermedio', 'Avanzado')),
    fecha_creacion  DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE ejercicio (
    id_ejercicio    SERIAL PRIMARY KEY,
    nombre          VARCHAR(60) NOT NULL UNIQUE,
    grupo_muscular  VARCHAR(30) NOT NULL,
    descripcion     VARCHAR(200)
);

CREATE TABLE rutina_ejercicio (
    id_rutina      INT REFERENCES rutina,
    id_ejercicio   INT REFERENCES ejercicio,
    series         INT NOT NULL CHECK (series > 0),
    repeticiones   INT NOT NULL CHECK (repeticiones > 0),
    peso_sugerido  NUMERIC(5,2),            -- en kg
    orden          INT NOT NULL,
    PRIMARY KEY (id_rutina, id_ejercicio)
);

CREATE TABLE producto (
    id_producto    SERIAL PRIMARY KEY,
    nombre         VARCHAR(60) NOT NULL UNIQUE,
    categoria      VARCHAR(15) NOT NULL CHECK (categoria IN ('Suplemento', 'Bebida')),
    precio_actual  NUMERIC(8,2) NOT NULL CHECK (precio_actual > 0),
    stock_actual   INT NOT NULL DEFAULT 0 CHECK (stock_actual >= 0),
    activo         BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE venta (
    id_venta     SERIAL PRIMARY KEY,
    id_socio     INT REFERENCES socio,      -- opcional: venta a cliente sin registro
    fecha_venta  TIMESTAMP NOT NULL DEFAULT LOCALTIMESTAMP(0),
    total        NUMERIC(10,2) NOT NULL DEFAULT 0,
    metodo_pago  VARCHAR(15) NOT NULL
                 CHECK (metodo_pago IN ('Efectivo', 'Tarjeta', 'Transferencia'))
);

CREATE TABLE detalle_venta (
    id_venta         INT REFERENCES venta,
    id_producto      INT REFERENCES producto,
    cantidad         INT NOT NULL CHECK (cantidad > 0),
    precio_unitario  NUMERIC(8,2) NOT NULL, -- precio histórico del momento de la venta
    subtotal         NUMERIC(10,2) GENERATED ALWAYS AS (cantidad * precio_unitario) STORED,
    PRIMARY KEY (id_venta, id_producto)
);

-- Usuario propio para la aplicación (no se usa postgres)
CREATE USER app WITH PASSWORD 'secreto';
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO app;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO app;
