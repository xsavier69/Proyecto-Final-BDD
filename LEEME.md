# Mass Gym

## Primera vez
1. Instalar PostgreSQL (puerto 5432) y las librerías: `pip install -r requirements.txt`
2. En pgAdmin: clic derecho en Databases > Create > Database, con el nombre `mass_gym`.
3. Clic derecho en `mass_gym` > Query Tool. Abrir y ejecutar `sql/1_tablas.sql` y después `sql/2_datos.sql`.

La app entra con el usuario `app`, que crea `1_tablas.sql`. Para usar otro, definir las variables de entorno `PGUSER` y `PGPASSWORD`.

## Abrir
`python main.py` (cédula de prueba: `0100000001`)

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
