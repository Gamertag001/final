# ~ Javier: Cree este archivo para que puedan iniciar la base de datos y sea la misma para todos los integrantes.
#
# Ejecucion:
# python .\scripts\init_db.py
import os
import sys
from werkzeug.security import generate_password_hash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.database import get_db


def create_roles_table(conn):
    cursor = conn.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS roles (
        id_rol SERIAL PRIMARY KEY,
        nombre_rol VARCHAR(50) UNIQUE NOT NULL,
        descripcion VARCHAR(255) DEFAULT ''
    );
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()


def create_usuarios_table(conn):
    cursor = conn.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id SERIAL PRIMARY KEY,
        nombre VARCHAR(50) UNIQUE NOT NULL,
        correo VARCHAR(120) UNIQUE NOT NULL,
        password VARCHAR(255) NOT NULL,
        fullname VARCHAR(150) DEFAULT '',
        id_rol INTEGER NOT NULL DEFAULT 1,
        creado_at TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
        FOREIGN KEY (id_rol) REFERENCES roles (id_rol)
    );
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()

def create_proyectos_table(conn):
    cursor = conn.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS proyectos (
        id_proyecto SERIAL PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        descripcion TEXT NOT NULL,
        monto_objetivo DECIMAL(12, 2) DEFAULT 0,
        monto_recaudado DECIMAL(12, 2) DEFAULT 0,
        fecha_creacion TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
        id_usuario INTEGER NOT NULL,
        estado varchar(50) DEFAULT 'activo',
        archivado BOOLEAN DEFAULT FALSE,
        archivado_en TIMESTAMP WITHOUT TIME ZONE NULL,
        archivado_por INTEGER NULL,
        FOREIGN KEY (id_usuario) REFERENCES usuarios (id),
        FOREIGN KEY (archivado_por) REFERENCES usuarios (id)
    );
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()


def add_archival_columns_to_proyectos(conn):
    cursor = conn.cursor()
    cursor.execute("""
        DO $$ 
        BEGIN 
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='proyectos' AND column_name='archivado') THEN
                ALTER TABLE proyectos ADD COLUMN archivado BOOLEAN DEFAULT FALSE;
            END IF;
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='proyectos' AND column_name='archivado_en') THEN
                ALTER TABLE proyectos ADD COLUMN archivado_en TIMESTAMP WITHOUT TIME ZONE NULL;
            END IF;
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                          WHERE table_name='proyectos' AND column_name='archivado_por') THEN
                ALTER TABLE proyectos ADD COLUMN archivado_por INTEGER NULL REFERENCES usuarios(id);
            END IF;
        END $$;
    """)
    conn.commit()
    cursor.close()


def create_gastos_table(conn):
    cursor = conn.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS gastos (
        id_gasto SERIAL PRIMARY KEY,
        id_proyecto INTEGER NOT NULL,
        categoria VARCHAR(100) NOT NULL,
        descripcion TEXT NOT NULL,
        monto DECIMAL(12, 2) NOT NULL,
        fecha_gasto DATE NOT NULL,
        archivo_nombre VARCHAR(255) NULL,
        archivo_path VARCHAR(500) NULL,
        id_usuario INTEGER NOT NULL,
        creado_en TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
        FOREIGN KEY (id_proyecto) REFERENCES proyectos (id_proyecto) ON DELETE CASCADE,
        FOREIGN KEY (id_usuario) REFERENCES usuarios (id)
    );
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()


def create_categorias_gasto_table(conn):
    cursor = conn.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS categorias_gasto (
        id_categoria SERIAL PRIMARY KEY,
        nombre VARCHAR(100) UNIQUE NOT NULL,
        descripcion VARCHAR(255) DEFAULT ''
    );
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()


def assign_default_categorias(conn):
    cursor = conn.cursor()
    sql = """
    INSERT INTO categorias_gasto (nombre, descripcion)
    VALUES
        ('Transporte', 'Gastos de transporte y movilidad'),
        ('Alimentos', 'Gastos de alimentacion'),
        ('Materiales', 'Materiales y suministros'),
        ('Servicios', 'Servicios profesionales'),
        ('Equipamiento', 'Equipos y herramientas'),
        ('Otros', 'Otros gastos varios')
    ON CONFLICT (nombre) DO NOTHING;
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()


def create_donaciones_table(conn):
    cursor = conn.cursor()
    sql = """
    CREATE TABLE IF NOT EXISTS donaciones (
        id_donacion SERIAL PRIMARY KEY,
        id_usuario INTEGER NOT NULL,
        id_proyecto INTEGER NOT NULL,
        monto DECIMAL(12, 2) NOT NULL,
        fecha_donacion TIMESTAMP WITHOUT TIME ZONE DEFAULT now(),
        FOREIGN KEY (id_usuario) REFERENCES usuarios (id),
        FOREIGN KEY (id_proyecto) REFERENCES proyectos (id_proyecto)
    );
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()

def assign_default_roles(conn):
    cursor = conn.cursor()
    sql = """
    INSERT INTO roles (id_rol, nombre_rol, descripcion)
    VALUES
        (1, 'Donador', 'Rol predeterminado para usuarios regulares'),
        (2, 'Admin', 'Rol para administradores con privilegios elevados'),
        (3, 'Coordinador', 'Rol para usuarios que pueden coordinar proyectos'),
        (5, 'Desactivado', 'Rol para usuarios desactivados')
    ON CONFLICT (id_rol) DO NOTHING;
    """
    cursor.execute(sql)
    conn.commit()
    cursor.close()


def assign_admin_user(conn):
    cursor = conn.cursor()
    hashed_password = generate_password_hash("admin123")
    sql = """
    INSERT INTO usuarios (nombre, correo, password, fullname, id_rol)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (nombre) DO NOTHING;
    """
    cursor.execute(sql, (
        "admin",
        "admin@gmail.com",
        hashed_password,
        "Administrador",
        2
    ))
    conn.commit()
    cursor.close()


def list_tables(conn):
    cur = conn.cursor()
    cur.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"
    )
    rows = cur.fetchall()
    cur.close()
    return [r[0] for r in rows]


def main():
    print("Obteniendo conexión a la base de datos...")
    conn = get_db()
    if not conn:
        print("No se pudo conectar a la base de datos. Revisa la configuración.")
        return

    try:
        print("Tablas actuales:", list_tables(conn))
        print("Creando tabla 'roles' si no existe...")
        create_roles_table(conn)
        print("Tablas actuales:", list_tables(conn))
        print("Creando tabla 'usuarios' si no existe...")
        create_usuarios_table(conn)
        print("Tablas actuales:", list_tables(conn))
        print("Creando tabla 'proyectos' si no existe...")
        create_proyectos_table(conn)
        print("Agregando columnas de archivado a proyectos...")
        add_archival_columns_to_proyectos(conn)
        print("Tablas actuales:", list_tables(conn))
        print("Creando tabla 'donaciones' si no existe...")
        create_donaciones_table(conn)
        print("Creando tabla 'gastos' si no existe...")
        create_gastos_table(conn)
        print("Creando tabla 'categorias_gasto' si no existe...")
        create_categorias_gasto_table(conn)
        print("Asignando roles predeterminados...")
        assign_default_roles(conn)
        print("Asignando categorias de gasto predeterminadas...")
        assign_default_categorias(conn)
        print("Asignando usuario administrador...")
        assign_admin_user(conn)

        print("Operación completada. Tablas ahora:", list_tables(conn))

    except Exception as e:
        print("Error creando las tablas:", e)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
