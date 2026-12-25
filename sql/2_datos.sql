-- MASS GYM - Datos de prueba (personas ficticias)
-- Las fechas se calculan desde CURRENT_DATE para que las consultas
-- siempre devuelvan resultados, sin importar el día en que se ejecute.

INSERT INTO socio (identificacion, nombres, apellidos, telefono, correo, fecha_registro) VALUES
('0100000001', 'Ana',     'Torres',   '0990000001', 'ana@ejemplo.com',     CURRENT_DATE - 200),
('0100000002', 'Bruno',   'Vega',     '0990000002', 'bruno@ejemplo.com',   CURRENT_DATE - 180),
('0100000003', 'Carla',   'Mendoza',  '0990000003', 'carla@ejemplo.com',   CURRENT_DATE - 150),
('0100000004', 'Diego',   'Paredes',  '0990000004', 'diego@ejemplo.com',   CURRENT_DATE - 120),
('0100000005', 'Elena',   'Ríos',     '0990000005', 'elena@ejemplo.com',   CURRENT_DATE - 100),
('0100000006', 'Fabián',  'Castro',   '0990000006', 'fabian@ejemplo.com',  CURRENT_DATE - 95),
('0100000007', 'Gabriela','León',     '0990000007', 'gabriela@ejemplo.com',CURRENT_DATE - 60),
('0100000008', 'Hugo',    'Salazar',  '0990000008', 'hugo@ejemplo.com',    CURRENT_DATE - 45);

INSERT INTO plan_membresia (nombre, duracion_dias, precio_base) VALUES
('Diario',      1,  3.00),
('Mensual',    30, 30.00),
('Trimestral', 90, 80.00);

-- fecha_fin = fecha_inicio + duración - 1
INSERT INTO membresia (id_socio, id_plan, fecha_inicio, fecha_fin, estado) VALUES
(1, 3, CURRENT_DATE - 110, CURRENT_DATE - 21, 'Vencida'),   -- 1: Ana (anterior)
(1, 3, CURRENT_DATE - 20,  CURRENT_DATE + 69, 'Activa'),    -- 2: Ana renovó
(2, 2, CURRENT_DATE - 10,  CURRENT_DATE + 19, 'Activa'),    -- 3
(3, 2, CURRENT_DATE - 75,  CURRENT_DATE - 46, 'Vencida'),   -- 4
(4, 3, CURRENT_DATE - 100, CURRENT_DATE - 11, 'Vencida'),   -- 5
(5, 2, CURRENT_DATE - 27,  CURRENT_DATE + 2,  'Activa'),    -- 6: por vencer
(6, 3, CURRENT_DATE - 50,  CURRENT_DATE + 39, 'Activa'),    -- 7
(7, 1, CURRENT_DATE - 5,   CURRENT_DATE - 5,  'Vencida'),   -- 8
(8, 2, CURRENT_DATE - 15,  CURRENT_DATE + 14, 'Activa');    -- 9

INSERT INTO pago (id_membresia, fecha_pago, monto, metodo_pago, referencia) VALUES
(1, CURRENT_DATE - 110, 75.00, 'Efectivo',      NULL),      -- precio anterior del plan
(2, CURRENT_DATE - 20,  40.00, 'Transferencia', 'TR-1001'), -- pagada en dos abonos
(2, CURRENT_DATE - 5,   40.00, 'Transferencia', 'TR-1002'),
(3, CURRENT_DATE - 10,  30.00, 'Efectivo',      NULL),
(4, CURRENT_DATE - 75,  30.00, 'Tarjeta',       'TC-2001'),
(5, CURRENT_DATE - 100, 80.00, 'Tarjeta',       'TC-2002'),
(6, CURRENT_DATE - 27,  30.00, 'Efectivo',      NULL),
(7, CURRENT_DATE - 50,  80.00, 'Transferencia', 'TR-1003'),
(8, CURRENT_DATE - 5,    3.00, 'Efectivo',      NULL),
(9, CURRENT_DATE - 15,  30.00, 'Tarjeta',       'TC-2003');

INSERT INTO asistencia (id_socio, fecha_hora_entrada) VALUES
(1, CURRENT_DATE - 1  + TIME '18:05'), (1, CURRENT_DATE - 3  + TIME '18:10'),
(1, CURRENT_DATE - 6  + TIME '18:20'), (1, CURRENT_DATE - 8  + TIME '07:15'),
(2, CURRENT_DATE - 1  + TIME '18:30'), (2, CURRENT_DATE - 2  + TIME '19:05'),
(2, CURRENT_DATE - 4  + TIME '18:45'), (2, CURRENT_DATE - 9  + TIME '19:15'),
(3, CURRENT_DATE - 50 + TIME '07:10'), (3, CURRENT_DATE - 55 + TIME '07:30'),
(4, CURRENT_DATE - 12 + TIME '18:00'), (4, CURRENT_DATE - 20 + TIME '20:10'),
(5, CURRENT_DATE - 2  + TIME '07:05'), (5, CURRENT_DATE - 5  + TIME '07:20'),
(5, CURRENT_DATE - 7  + TIME '18:15'),
(6, CURRENT_DATE - 40 + TIME '19:30'), (6, CURRENT_DATE - 45 + TIME '19:40'),
(7, CURRENT_DATE - 5  + TIME '10:00');
-- Hugo (8) no tiene ninguna asistencia

INSERT INTO entrenador (identificacion, nombres, apellidos, especialidad, telefono) VALUES
('0200000001', 'Marco',  'Andrade', 'Musculación', '0980000001'),
('0200000002', 'Sofía',  'Molina',  'Yoga',        '0980000002'),
('0200000003', 'Tomás',  'Rivas',   'Crossfit',    '0980000003');

INSERT INTO clase (id_entrenador, nombre, dia_semana, hora_inicio, hora_fin, cupo_maximo) VALUES
(2, 'Yoga',      'Lunes',     '07:00', '08:00', 15),
(3, 'Crossfit',  'Miércoles', '18:00', '19:00', 12),
(1, 'Funcional', 'Viernes',   '19:00', '20:00', 3);   -- cupo lleno

INSERT INTO inscripcion_clase (id_socio, id_clase) VALUES
(1, 1), (5, 1), (1, 2), (2, 2), (6, 2), (2, 3), (5, 3), (8, 3);

INSERT INTO rutina (id_entrenador, id_socio, nombre, objetivo, nivel) VALUES
(1, 1,    'Fuerza A',       'Ganar masa muscular', 'Intermedio'),
(3, 2,    'Quema total',    'Bajar de peso',       'Avanzado'),
(1, NULL, 'Inicio general', 'Adaptación',          'Principiante');

INSERT INTO ejercicio (nombre, grupo_muscular, descripcion) VALUES
('Press de banca', 'Pecho',    'Empuje con barra acostado'),
('Sentadilla',     'Piernas',  'Flexión de rodillas con barra'),
('Peso muerto',    'Espalda',  'Levantar la barra desde el suelo'),
('Curl de bíceps', 'Brazos',   'Flexión de codo con mancuernas'),
('Plancha',        'Abdomen',  'Mantener el cuerpo recto (repeticiones = segundos)');

INSERT INTO rutina_ejercicio (id_rutina, id_ejercicio, series, repeticiones, peso_sugerido, orden) VALUES
(1, 1, 4, 10, 40, 1), (1, 2, 4, 10, 60, 2), (1, 4, 3, 12, 10, 3),
(2, 3, 5,  8, 70, 1), (2, 2, 4, 15, 40, 2), (2, 5, 3, 60, NULL, 3),
(3, 2, 3, 12, 20, 1), (3, 5, 3, 30, NULL, 2);

-- stock_actual ya es el stock que queda después de las ventas de abajo
INSERT INTO producto (nombre, categoria, precio_actual, stock_actual) VALUES
('Proteína Whey 1kg', 'Suplemento', 45.00, 12),
('Creatina 300g',     'Suplemento', 25.00, 10),
('Barra de proteína', 'Suplemento',  2.50, 40),
('Agua 500ml',        'Bebida',      0.75, 60),
('Bebida isotónica',  'Bebida',      1.50, 35);

INSERT INTO venta (id_socio, fecha_venta, total, metodo_pago) VALUES
(1,    CURRENT_DATE - 6 + TIME '19:20', 46.50, 'Tarjeta'),
(2,    CURRENT_DATE - 4 + TIME '19:50',  6.50, 'Efectivo'),
(NULL, CURRENT_DATE - 3 + TIME '10:30',  4.50, 'Efectivo'),
(5,    CURRENT_DATE - 2 + TIME '08:10', 27.25, 'Transferencia');

INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario) VALUES
(1, 1, 1, 45.00), (1, 4, 2, 0.75),
(2, 3, 2,  2.50), (2, 5, 1, 1.50),
(3, 4, 4,  0.75), (3, 5, 1, 1.50),
(4, 2, 1, 25.00), (4, 4, 3, 0.75);
