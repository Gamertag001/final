from flask import render_template
from flask_login import login_required, current_user
from decorators import rol_required
from src.database import get_db
from src.models.ModelDonacion import ModelDonacion

# Vista principal del donador (rol 1)
@login_required
@rol_required(1, 2)  # El rol 1 y 2 pueden entrar
def home():
    """
    Vista principal del donador o administrador.
    - Requiere iniciar sesión.
    - Solo accesible para roles 1 (donador) y 2 (admin).
    """
    db = get_db()
    try:
        # Obtener donaciones del usuario actual
        donaciones = ModelDonacion.get_by_user(db, current_user.id)
        
        # Calcular estadísticas
        total_donado = sum(d.monto for d in donaciones) if donaciones else 0
        numero_donaciones = len(donaciones) if donaciones else 0
        numero_proyectos = len(set(d.id_proyecto for d in donaciones)) if donaciones else 0
        
    finally:
        db.close()
    
    return render_template('donador/home.html', 
                         total_donado=total_donado,
                         numero_donaciones=numero_donaciones,
                         numero_proyectos=numero_proyectos)
