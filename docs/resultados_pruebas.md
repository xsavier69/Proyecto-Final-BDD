# Resultados de las pruebas

Ejecutadas el 29/12/2026 con `python pruebas.py`: **38 de 38 pruebas correctas**.

| N.º | Tipo | Caso | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| 1 | Operación válida | Contratar un plan de 30 días: vence el día 30 | 2027-01-27 | 2027-01-27 | Correcto |
| 2 | Operación válida | El pago guarda el precio del plan | 25.00 | 25.00 | Correcto |
| 3 | Operación válida | Renovar estando vigente: se suman 30 días | 2027-02-26 | 2027-02-26 | Correcto |
| 4 | Operación válida | Entrada de un socio vigente: se registra | 1 asistencia | 1 asistencia | Correcto |
| 5 | Operación inválida | Entrada de un socio vencido: no se registra | 0 asistencias | 0 asistencias | Correcto |
| 6 | Operación inválida | Entrada con una cédula que no existe | No existe un socio con esa cédula. | No existe un socio con esa cédula. | Correcto |
| 7 | Operación inválida | Inyección SQL en la cédula: se trata como texto | No existe un socio con esa cédula. | No existe un socio con esa cédula. | Correcto |
| 8 | Operación inválida | Socio sin nombres | Llene cédula, nombres y apellidos. | Llene cédula, nombres y apellidos. | Correcto |
| 9 | Operación válida | Inscribir en una clase con cupo | 1 inscrito | 1 inscrito | Correcto |
| 10 | Operación inválida | Inscribir dos veces al mismo socio | Ese registro ya existe. | Ese registro ya existe. | Correcto |
| 11 | Operación válida | Inscribir al segundo socio (cupo 2) | 2 inscritos | 2 inscritos | Correcto |
| 12 | Operación inválida | Inscribir cuando la clase está llena | La clase ya no tiene cupos. | La clase ya no tiene cupos. | Correcto |
| 13 | Operación válida | Vender 3 unidades a $2 | 6.00 | 6.00 | Correcto |
| 14 | Operación válida | La venta descuenta el stock (10-3) | 7 | 7 | Correcto |
| 15 | Operación inválida | Vender 2 productos y del segundo no hay stock | No hay stock suficiente, no se guardó la venta. | No hay stock suficiente, no se guardó la venta. | Correcto |
| 16 | Operación válida | ROLLBACK: la venta fallida no dejó cambios | stock 7, 0 ventas nuevas | stock 7, 0 ventas nuevas | Correcto |
| 17 | Operación válida | Al subir el precio, la venta anterior lo conserva | 2.00 | 2.00 | Correcto |
| 18 | Restricción | UNIQUE: cédula repetida | Error UniqueViolation | Error UniqueViolation | Correcto |
| 19 | Restricción | NOT NULL: socio sin nombres | Error NotNullViolation | Error NotNullViolation | Correcto |
| 20 | Restricción | FK: membresía de un socio inexistente | Error ForeignKeyViolation | Error ForeignKeyViolation | Correcto |
| 21 | Restricción | FK: cambiar el id de un socio con membresías | Error ForeignKeyViolation | Error ForeignKeyViolation | Correcto |
| 22 | Restricción | CHECK: membresía que termina antes de empezar | Error CheckViolation | Error CheckViolation | Correcto |
| 23 | Restricción | CHECK: pago negativo | Error CheckViolation | Error CheckViolation | Correcto |
| 24 | Restricción | CHECK: método de pago no permitido | Error CheckViolation | Error CheckViolation | Correcto |
| 25 | Restricción | CHECK: stock negativo | Error CheckViolation | Error CheckViolation | Correcto |
| 26 | Restricción | CHECK: día de la semana inválido | Error CheckViolation | Error CheckViolation | Correcto |
| 27 | Restricción | PK compuesta: producto repetido en una venta | Error UniqueViolation | Error UniqueViolation | Correcto |
| 28 | Restricción | Columna calculada: escribir el subtotal a mano | Error GeneratedAlways | Error GeneratedAlways | Correcto |
| 29 | Restricción | Permisos: el usuario app no puede borrar | Error InsufficientPrivilege | Error InsufficientPrivilege | Correcto |
| 30 | Consulta | 1. Socio con la membresía vencida ayer | Aparece | Aparece | Correcto |
| 31 | Consulta | 1. Socio con la membresía vigente | No aparece | No aparece | Correcto |
| 32 | Consulta | 1. El vencido renueva: tiene otra vigente | No aparece | No aparece | Correcto |
| 33 | Consulta | 2. Tres pagos de $25 del plan de prueba este mes | 75.00 | 75.00 | Correcto |
| 34 | Consulta | 3. Tres entradas a las 03:15 suman en la hora 3 | 3 | 3 | Correcto |
| 35 | Consulta | 4. Socio que nunca ha asistido | Aparece | Aparece | Correcto |
| 36 | Consulta | 4. Última entrada hace 31 días | Aparece | Aparece | Correcto |
| 37 | Consulta | 4. Última entrada ayer | No aparece | No aparece | Correcto |
| 38 | Consulta | 5. Unidades vendidas del producto de prueba | 3 | 3 | Correcto |
