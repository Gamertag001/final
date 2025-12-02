import psycopg2
from config import config

# Obtener la configuración de desarrollo
CURRENT_CONFIG = config["development"]


def get_db():
    """Establece y retorna una conexión activa a la base de datos PostgreSQL."""
    try:
        connection = psycopg2.connect(
            host=CURRENT_CONFIG.PG_HOST,
            user=CURRENT_CONFIG.PG_USER,
            password=CURRENT_CONFIG.PG_PASSWORD,
            database=CURRENT_CONFIG.PG_DB,
            # ~ Javier: Añadi esta linea para poder conectar la BD en caso de que el puerto sea distinto a "5432" como es mi caso
            port=getattr(
                CURRENT_CONFIG, "PG_PORT", 5432
            ),  # <- Por defecto es "5432" si se desea cambiar ejecutar --> $Env:DB_PORT = "5433"
        )

        # 1. ¡IMPORTANTE! NO cerramos la conexión aquí. La retornamos activa.
        return connection

    except psycopg2.OperationalError as e:
        print(f"❌ Error al conectar a la base de datos PostgreSQL: {e}")
        return None


# =======================================================
# BLOQUE DE PRUEBA (if __name__ == '__main__':)
# =======================================================

if __name__ == "__main__":
    conn = get_db()

    if conn:
        print("✅ Conexión exitosa a la base de datos PostgreSQL.")

        try:
            # Creamos un cursor para ejecutar comandos SQL
            cursor = conn.cursor()

            # Consulta SQL para obtener todos los datos de la tabla 'roles'
            # (Incluso si está vacía, el cursor contendrá la metadata de las columnas)
            cursor.execute("SELECT * FROM usuarios LIMIT 1")

            # Obtenemos la descripción de las columnas desde el cursor
            column_names = [desc[0] for desc in cursor.description]

            print("\n--- Columnas de la tabla 'roles' ---")
            print(column_names)
            print("-------------------------------------")

        except psycopg2.Error as e:
            print(f"❌ Error al intentar leer la tabla 'roles': {e}")

        finally:
            # 2. CERRAR la conexión después de usarla
            cursor.close()
            conn.close()
            print("Conexión a la BD cerrada.")
    else:
        print("Fallo la conexión. No se pudo inspeccionar la tabla.")
