from flask import Flask, redirect, url_for, flash, render_template
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager, login_user, logout_user, login_required
from config import config
from src.database import get_db # Importamos la función de conexión
import sys # Necesario para salir si hay un error crítico
import psycopg2 # Necesario para manejar la excepción de PostgreSQL
import os

# Controladores
from src.controllers import auth_controller # Asumo que auth_controller existe
from src.controllers import admin_controller, donador_controller, disabled_controller # Asumo que existen
from src.controllers import coordinador_controller
from src.controllers import proyecto_controller
from src.controllers import donacion_controller
from src.controllers import reportes_controller
from src.controllers import gasto_controller
from src.models.ModelUser import ModelUser

app = Flask(__name__)
# Cargar configuración según el entorno (production o development)
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config.get(env, config['development']))

# Seguridad y login
csrf = CSRFProtect(app)
login_manager_app = LoginManager(app)
login_manager_app.login_view = 'login'


# Cargar usuario activo (usado por Flask-Login)
@login_manager_app.user_loader
def load_user(id):
    # La conexión debe abrirse y cerrarse en esta función
    db = get_db() 
    if db is None:
        # Si la conexión falla aquí, retornamos None
        return None 
        
    # Asumo que ModelUser.get_by_id puede manejar la conexión (db)
    user = ModelUser.get_by_id(db, id)
    db.close()
    return user


# ---------------------- RUTAS PRINCIPALES ----------------------

# rutas de AUTH
app.add_url_rule('/', view_func=auth_controller.index)
app.add_url_rule('/login', view_func=auth_controller.login, methods=['GET', 'POST'])
app.add_url_rule('/logout', view_func=auth_controller.logout)
app.add_url_rule('/register', view_func=auth_controller.register, methods=['GET', 'POST'])

# rutas de ADMIN
app.add_url_rule('/admin', view_func=admin_controller.panel)
app.add_url_rule('/admin/usuarios', view_func=admin_controller.manage_user)
app.add_url_rule('/admin/usuarios/editar/<int:user_id>', view_func=admin_controller.edit_user, methods=['GET', 'POST'])
app.add_url_rule('/admin/usuarios/eliminar/<int:user_id>', view_func=admin_controller.delete_user)
app.add_url_rule('/admin/usuarios/activar/<int:user_id>', view_func=admin_controller.toggle_user_status, methods=['POST'])
app.add_url_rule('/admin/reportes', view_func=reportes_controller.reportes)


# rutas de DONADOR
app.add_url_rule('/home', view_func=donador_controller.home)

# ruta de USUARIO DESACTIVADO
app.add_url_rule('/disabled', view_func=disabled_controller.disabled_page)

#rutas de COORDINADOR
app.add_url_rule('/coordinador', view_func=coordinador_controller.panel_coordinador)
app.add_url_rule('/coordinador/proyecto/crear', view_func=coordinador_controller.crear_proyecto, methods=['GET','POST'])
app.add_url_rule('/coordinador/proyecto/editar/<int:id_proyecto>', view_func=coordinador_controller.editar_proyecto, methods=['GET','POST'])
app.add_url_rule('/coordinador/proyecto/<int:id_proyecto>/donaciones', view_func=coordinador_controller.ver_donaciones_proyecto)
app.add_url_rule('/coordinador/proyecto/<int:id_proyecto>/archivar', view_func=coordinador_controller.archivar_proyecto, methods=['POST'])
app.add_url_rule('/coordinador/proyecto/<int:id_proyecto>/desarchivar', view_func=coordinador_controller.desarchivar_proyecto, methods=['POST'])
app.add_url_rule('/coordinador/reportes', view_func=coordinador_controller.reportes_coordinador)

# rutas de GASTOS
app.add_url_rule('/coordinador/proyecto/<int:id_proyecto>/gastos', view_func=gasto_controller.listar_gastos_proyecto)
app.add_url_rule('/coordinador/proyecto/<int:id_proyecto>/gastos/crear', view_func=gasto_controller.crear_gasto, methods=['GET','POST'])
app.add_url_rule('/coordinador/gasto/<int:id_gasto>/editar', view_func=gasto_controller.editar_gasto, methods=['GET','POST'])
app.add_url_rule('/coordinador/gasto/<int:id_gasto>/eliminar', view_func=gasto_controller.eliminar_gasto, methods=['POST'])
app.add_url_rule('/coordinador/gasto/<int:id_gasto>/comprobante', view_func=gasto_controller.descargar_comprobante)

# rutas de PROYECTOS PUBLICOS
app.add_url_rule('/proyectos', view_func=proyecto_controller.listar_proyectos)
app.add_url_rule('/proyecto/<int:id_proyecto>', view_func=proyecto_controller.detalle_proyecto)
app.add_url_rule('/proyecto/<int:id_proyecto>/donar', view_func=proyecto_controller.formulario_donacion, methods=['GET','POST'])

# rutas de DONACIONES
app.add_url_rule('/donaciones/historial', view_func=donacion_controller.historial_donaciones_usuario)

# ---------------------- MANEJADORES DE ERRORES ----------------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error/404.html'), 404

# Manejo de error de conexión de base de datos
def init_db_connection():
    '''Verifica si la base de datos está disponible antes de ejecutar la aplicación'''
    try:
        db = get_db()
        if db is None:
            raise Exception("No se pudo establecer conexión con la base de datos")
        db.close()
    except psycopg2.OperationalError as e:
        print(f"Error al conectar a la base de datos: {e}")
        sys.exit(1)

if __name__ == '__main__':
    init_db_connection()
    app.run(host='0.0.0.0', port=5000, debug=True)
