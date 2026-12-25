-- MASS GYM - Las 5 consultas de la guía
-- La interfaz (app.py) lee este mismo archivo: una consulta por cada punto y coma.

-- 1. Socios con membresía vencida
SELECT s.identificacion AS cedula,
       s.nombres || ' ' || s.apellidos AS socio,
       s.telefono,
       MAX(m.fecha_fin) AS vencio_el
FROM socio s
JOIN membresia m ON m.id_socio = s.id_socio
WHERE m.fecha_fin < CURRENT_DATE
  AND m.estado <> 'Cancelada'
  AND NOT EXISTS (SELECT 1
                  FROM membresia v
                  WHERE v.id_socio = s.id_socio
                    AND v.fecha_fin >= CURRENT_DATE
                    AND v.estado <> 'Cancelada')
GROUP BY s.id_socio
ORDER BY vencio_el;

-- 2. Ingresos por mes y por plan
SELECT TO_CHAR(pa.fecha_pago, 'YYYY-MM') AS mes,
       pl.nombre AS plan,
       SUM(pa.monto) AS ingresos
FROM pago pa
JOIN membresia m ON m.id_membresia = pa.id_membresia
JOIN plan_membresia pl ON pl.id_plan = m.id_plan
GROUP BY mes, pl.nombre
ORDER BY mes DESC, ingresos DESC;

-- 3. Horas de mayor asistencia
SELECT EXTRACT(HOUR FROM fecha_hora_entrada)::INT AS hora,
       COUNT(*) AS ingresos
FROM asistencia
GROUP BY hora
ORDER BY ingresos DESC, hora;

-- 4. Socios que no asisten hace 30 días
SELECT s.identificacion AS cedula,
       s.nombres || ' ' || s.apellidos AS socio,
       s.telefono,
       MAX(a.fecha_hora_entrada) AS ultima_entrada
FROM socio s
LEFT JOIN asistencia a ON a.id_socio = s.id_socio
GROUP BY s.id_socio
HAVING MAX(a.fecha_hora_entrada) < CURRENT_DATE - INTERVAL '30 days'
    OR MAX(a.fecha_hora_entrada) IS NULL
ORDER BY ultima_entrada;

-- 5. Productos más vendidos
SELECT p.nombre AS producto,
       SUM(d.cantidad) AS unidades_vendidas
FROM detalle_venta d
JOIN producto p ON p.id_producto = d.id_producto
GROUP BY p.id_producto, p.nombre
ORDER BY unidades_vendidas DESC, p.nombre;
