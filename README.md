# Mass Gym

Trabajo final de Base de Datos I: base de datos en PostgreSQL y aplicación en Python (PyQt6) para un gimnasio.

| Indicador | Evidencia |
|---|---|
| PI 2.1 Modelo ER | [Modelo conceptual](docs/modelo_er.png) y secciones 2 y 3 del [informe](docs/Informe_Mass_Gym.pdf) |
| PI 2.2 Implementación SQL | [Tablas](sql/1_tablas.sql), [datos](sql/2_datos.sql), [consultas](sql/3_consultas.sql) y la aplicación |
| PI 2.3 Pruebas | [pruebas.py](pruebas.py) y sus [resultados](docs/resultados_pruebas.md) |
| PI 2.4 Documentación | [Informe](docs/Informe_Mass_Gym.pdf) y [modelo lógico](docs/modelo_logico.png) |

Los archivos `.drawio` de `docs/` son los diagramas editables.

## Primera vez
1. Instalar PostgreSQL (puerto 5432) y las librerías: `pip install -r requirements.txt`
2. En pgAdmin: clic derecho en Databases > Create > Database, con el nombre `mass_gym`.
3. Clic derecho en `mass_gym` > Query Tool. Abrir y ejecutar `sql/1_tablas.sql` y después `sql/2_datos.sql`.

La app entra con el usuario `app`, que crea `1_tablas.sql`. Para usar otro, definir las variables de entorno `PGUSER` y `PGPASSWORD`.

## Abrir
`python main.py` (cédula de prueba: `0100000001`)

## Pruebas
`python pruebas.py` compara lo esperado con lo obtenido y al final deshace los cambios.

## Respaldo (desde la carpeta bin de PostgreSQL)
- Crear: `pg_dump -U postgres -W -F c -b -v -f mass_gym.backup mass_gym`
- Restaurar en una base vacía: `pg_restore -U postgres -W -d mass_gym -v mass_gym.backup`

El usuario `app` no va en el respaldo. En otra computadora hay que crearlo antes de restaurar:
`CREATE USER app WITH PASSWORD 'secreto';`

## Si se cambia una ventana en Qt Designer
Volver a convertirla, por ejemplo: `pyuic6 archivos_ui/frmSocio.ui -o vista/ventanas/frmSocio.py`

## Carpetas
- `archivos_ui/`: ventanas de Qt Designer
- `vista/ventanas/`: las mismas ventanas convertidas a Python (no se editan a mano)
- `vista/`: lo que hace cada pantalla
- `controlador/`: operaciones y consultas
- `persistencia/`: conexión a PostgreSQL con psycopg
- `sql/`: tablas, datos y las 5 consultas
