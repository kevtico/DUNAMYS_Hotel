from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql

app = Flask(__name__)

# Configuración de la Base de Datos
db_user = 'root'
db_password = 'U!A2025' 
db_host = 'localhost'
db_name = 'gestion_hoteles'

app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'tu_super_secreto_aqui'  # Cambia esto por una clave secreta real

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'gestion_login'

class Roles(db.Model):
    __tablename__ = 'Roles'
    rol_id = db.Column(db.Integer, primary_key=True)
    nombre_rol = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.Text)

class Usuarios(UserMixin, db.Model):
    __tablename__ = 'Usuarios'
    usuario_id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(100), unique=True, nullable=False)
    contrasena = db.Column(db.String(255), nullable=False)
    rol_id = db.Column(db.Integer, db.ForeignKey('Roles.rol_id'))
    nombre_completo = db.Column(db.String(255))
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    
    # Relationship
    role = db.relationship('Roles', backref='usuarios')
    
    def get_id(self):
        return (self.usuario_id)

@login_manager.user_loader
def load_user(user_id):
    return Usuarios.query.get(int(user_id))

# --- Rutas Públicas / Vista del Cliente ---

@app.route('/')
def index():
    return render_template('index.html')

# --- Rutas del Panel de Gestión / Vista del Personal ---

@app.route('/gestion/login', methods=['GET', 'POST'])
def gestion_login():
    if current_user.is_authenticated:
        return redirect(url_for('gestion_dashboard'))
    
    if request.method == 'POST':
        nombre_usuario = request.form['nombre_usuario']
        contrasena = request.form['contrasena']
        usuario = Usuarios.query.filter_by(nombre_usuario=nombre_usuario).first()
        
        if usuario and check_password_hash(usuario.contrasena, contrasena):
            login_user(usuario)
            return redirect(url_for('gestion_dashboard'))
        else:
            flash('Credenciales incorrectas. Inténtalo de nuevo.')
            return redirect(url_for('gestion_login'))
            
    return render_template('login.html')

@app.route('/gestion/logout')
@login_required
def gestion_logout():
    logout_user()
    return redirect(url_for('gestion_login'))

@app.route('/gestion')
@login_required
def gestion_dashboard():
    return render_template('gestion_dashboard.html')

@app.route('/gestion/reservas')
@login_required
def gestion_reservas():
    return render_template('reservas.html')

@app.route('/gestion/habitaciones')
@login_required
def gestion_habitaciones():
    return render_template('habitaciones.html')

@app.route('/gestion/consultas')
@login_required
def gestion_consultas():
    return render_template('consultas.html')

@app.route('/gestion/facturacion')
@login_required
def gestion_facturacion():
    return render_template('facturacion.html')

@app.route('/gestion/reportes')
@login_required
def gestion_reportes():
    return render_template('reportes.html')

@app.route('/check_session')
def check_session():
    if current_user.is_authenticated:
        return jsonify({'logged_in': True, 'username': current_user.nombre_usuario})
    return jsonify({'logged_in': False})

@login_manager.unauthorized_handler
def unauthorized():
    flash('Debes iniciar sesión para acceder a esta página.')
    return redirect(url_for('gestion_login'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)
    app.run(debug=True)