from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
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
    usuarios = db.relationship('Usuarios', backref='rol', lazy=True)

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

# --- Decorador para Control de Acceso por Rol ---
def role_required(*roles):
    """Decorator to require specific roles for a route"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.rol and current_user.rol.nombre_rol not in roles:
                flash('No tienes permisos para acceder a esta página.')
                return redirect(url_for('gestion_dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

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

@app.route('/gestion/usuarios')
@login_required
@role_required('Administrador')
def gestion_usuarios():
    usuarios = Usuarios.query.join(Roles).all()
    return render_template('gestion_usuarios.html', usuarios=usuarios)

@app.route('/gestion/usuarios/crear', methods=['GET', 'POST'])
@login_required
@role_required('Administrador')
def crear_usuario():
    if request.method == 'POST':
        nombre_usuario = request.form['nombre_usuario']
        contrasena = request.form['contrasena']
        rol_id = request.form['rol_id']
        
        # Check if user already exists
        existing_user = Usuarios.query.filter_by(nombre_usuario=nombre_usuario).first()
        if existing_user:
            flash('El nombre de usuario ya existe. Por favor, elige otro.')
            roles = Roles.query.all()
            return render_template('crear_usuario.html', roles=roles)
        
        # Create new user with hashed password
        hashed_password = generate_password_hash(contrasena)
        nuevo_usuario = Usuarios(
            nombre_usuario=nombre_usuario,
            contrasena=hashed_password,
            rol_id=rol_id
        )
        
        try:
            db.session.add(nuevo_usuario)
            db.session.commit()
            flash('Usuario creado exitosamente.')
            return redirect(url_for('gestion_usuarios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear usuario: {str(e)}')
            roles = Roles.query.all()
            return render_template('crear_usuario.html', roles=roles)
    
    # GET request
    roles = Roles.query.all()
    return render_template('crear_usuario.html', roles=roles)

@app.route('/gestion/usuarios/editar/<int:usuario_id>', methods=['GET', 'POST'])
@login_required
@role_required('Administrador')
def editar_usuario(usuario_id):
    usuario = Usuarios.query.get_or_404(usuario_id)
    
    if request.method == 'POST':
        usuario.nombre_usuario = request.form['nombre_usuario']
        usuario.rol_id = request.form['rol_id']
        
        # Only update password if a new one is provided
        nueva_contrasena = request.form.get('contrasena')
        if nueva_contrasena:
            usuario.contrasena = generate_password_hash(nueva_contrasena)
        
        try:
            db.session.commit()
            flash('Usuario actualizado exitosamente.')
            return redirect(url_for('gestion_usuarios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar usuario: {str(e)}')
    
    roles = Roles.query.all()
    return render_template('editar_usuario.html', usuario=usuario, roles=roles)

@app.route('/gestion/usuarios/eliminar/<int:usuario_id>', methods=['POST'])
@login_required
@role_required('Administrador')
def eliminar_usuario(usuario_id):
    usuario = Usuarios.query.get_or_404(usuario_id)
    
    # Prevent deleting yourself
    if usuario.usuario_id == current_user.usuario_id:
        flash('No puedes eliminar tu propio usuario.')
        return redirect(url_for('gestion_usuarios'))
    
    try:
        db.session.delete(usuario)
        db.session.commit()
        flash('Usuario eliminado exitosamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar usuario: {str(e)}')
    
    return redirect(url_for('gestion_usuarios'))

@app.route('/gestion/roles')
@login_required
@role_required('Administrador')
def gestion_roles():
    roles = Roles.query.all()
    return render_template('gestion_roles.html', roles=roles)

@app.route('/gestion/roles/permisos')
@login_required
@role_required('Administrador')
def permisos_roles():
    return render_template('permisos_roles.html')

@app.route('/gestion/roles/crear', methods=['POST'])
@login_required
@role_required('Administrador')
def crear_rol():
    nombre_rol = request.form['nombre_rol']
    
    # Check if role already exists
    existing_rol = Roles.query.filter_by(nombre_rol=nombre_rol).first()
    if existing_rol:
        flash('El rol ya existe.')
        return redirect(url_for('gestion_roles'))
    
    nuevo_rol = Roles(nombre_rol=nombre_rol)
    
    try:
        db.session.add(nuevo_rol)
        db.session.commit()
        flash('Rol creado exitosamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al crear rol: {str(e)}')
    
    return redirect(url_for('gestion_roles'))

@app.route('/gestion/roles/editar/<int:rol_id>', methods=['POST'])
@login_required
@role_required('Administrador')
def editar_rol(rol_id):
    rol = Roles.query.get_or_404(rol_id)
    nombre_rol = request.form['nombre_rol']
    
    # Check if another role has this name
    existing_rol = Roles.query.filter_by(nombre_rol=nombre_rol).first()
    if existing_rol and existing_rol.rol_id != rol_id:
        flash('Ya existe otro rol con ese nombre.')
        return redirect(url_for('gestion_roles'))
    
    rol.nombre_rol = nombre_rol
    
    try:
        db.session.commit()
        flash('Rol actualizado exitosamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al actualizar rol: {str(e)}')
    
    return redirect(url_for('gestion_roles'))

@app.route('/gestion/roles/eliminar/<int:rol_id>', methods=['POST'])
@login_required
@role_required('Administrador')
def eliminar_rol(rol_id):
    rol = Roles.query.get_or_404(rol_id)
    
    # Check if role has users
    if len(rol.usuarios) > 0:
        flash('No se puede eliminar un rol que tiene usuarios asignados.')
        return redirect(url_for('gestion_roles'))
    
    try:
        db.session.delete(rol)
        db.session.commit()
        flash('Rol eliminado exitosamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar rol: {str(e)}')
    
    return redirect(url_for('gestion_roles'))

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
    app.run(debug=True)