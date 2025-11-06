from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import pymysql


app = Flask(__name__)

# Configuración de la Base de Datos
db_user = 'root'
db_password = 'U!A2025' 
db_host = 'localhost'
db_name = 'gestion_hoteles'

app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Roles(db.Model):
    __tablename__ = 'Roles'
    rol_id = db.Column(db.Integer, primary_key=True)
    nombre_rol = db.Column(db.String(50), unique=True, nullable=False)

class Usuarios(UserMixin, db.Model):
    __tablename__ = 'Usuarios'
    usuario_id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(100), unique=True, nullable=False)
    contrasena = db.Column(db.String(255), nullable=False)
    rol_id = db.Column(db.Integer, db.ForeignKey('Roles.rol_id'))
    
    def get_id(self):
        return (self.usuario_id)

@login_manager.user_loader
def load_user(user_id):
    return Usuarios.query.get(int(user_id))

# --- Rutas Públicas / Vista del Cliente ---

@app.route('/')
def index():
    """
    NUEVO: Esta es la página de inicio que ven los clientes.
    Utiliza la plantilla 'base_cliente.html'.
    """
    return render_template('index.html')



# --- Rutas del Panel de Gestión / Vista del Personal ---

@app.route('/gestion')
def gestion_dashboard():
    """
    NUEVO: Esta es la página principal del panel de gestión.
    Utiliza la plantilla 'base_gestion.html'.
    """
    return render_template('gestion_dashboard.html')

@app.route('/gestion/reservas')
def gestion_reservas():
    """Muestra la página de gestión de reservas del personal."""
    return render_template('reservas.html')

@app.route('/gestion/habitaciones')
def gestion_habitaciones():
    """Muestra la página de estado de las habitaciones."""
    return render_template('habitaciones.html')

@app.route('/gestion/consultas')
def gestion_consultas():
    """Muestra la página de consultas y reportes."""
    return render_template('consultas.html')

@app.route('/gestion/facturacion')
def gestion_facturacion():
    """Muestra la página de facturación."""
    return render_template('facturacion.html')

@app.route('/gestion/reportes')
def gestion_reportes():
    """Muestra la página de generación de reportes."""
    return render_template('reportes.html')


# --- Ruta de Login (común para ambos) ---

@app.route('/login')
def login():
    """
    Muestra la página de inicio de sesión. La lógica para diferenciar
    entre cliente y personal se añadirá aquí más adelante.
    """
    return render_template('login.html')


"""


Esta es una prueba de que Esteban Solis está haciendo un commit


"""

if __name__ == '__main__':
    app.run(debug=True, port=5001)