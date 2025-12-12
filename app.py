from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import pymysql
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy import and_, or_
import csv
import io
from io import BytesIO
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

app = Flask(__name__)

db_user = 'root'
db_password = 'U!A2025' 
db_host = 'localhost'
db_name = 'gestion_hoteles'

app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'tu_super_secreto_aqui'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'gestion_login'

class Roles(db.Model):
    __tablename__ = 'Roles'
    rol_id = db.Column(db.Integer, primary_key=True)
    nombre_rol = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    usuarios = db.relationship('Usuarios', backref='rol', lazy=True)

class Usuarios(UserMixin, db.Model):
    __tablename__ = 'Usuarios'
    usuario_id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(100), unique=True, nullable=False)
    contrasena = db.Column(db.String(255), nullable=False)
    rol_id = db.Column(db.Integer, db.ForeignKey('Roles.rol_id'))
    nombre_completo = db.Column(db.String(255))
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    
    def get_id(self):
        return (self.usuario_id)

class Huespedes(db.Model):
    __tablename__ = 'Huespedes'
    huesped_id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido1 = db.Column(db.String(100), nullable=False)
    apellido2 = db.Column(db.String(100))
    cedula = db.Column(db.String(50), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    correo_electronico = db.Column(db.String(255), unique=True, nullable=False)
    fecha_creacion = db.Column(db.DateTime)

class Habitaciones(db.Model):
    __tablename__ = 'Habitaciones'
    habitacion_id = db.Column(db.Integer, primary_key=True)
    numero_habitacion = db.Column(db.String(10), unique=True, nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    capacidad = db.Column(db.Integer, nullable=False, default=2)
    precio_noche = db.Column(db.Numeric(10, 2), nullable=False)
    estado = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.Text)

class Reservas(db.Model):
    __tablename__ = 'Reservas'
    reserva_id = db.Column(db.Integer, primary_key=True)
    huesped_id = db.Column(db.Integer, db.ForeignKey('Huespedes.huesped_id'))
    fecha_entrada = db.Column(db.Date, nullable=False)
    fecha_salida = db.Column(db.Date, nullable=False)
    numero_huespedes = db.Column(db.Integer, nullable=False)
    tipo_habitacion = db.Column(db.String(50))
    estado_reserva = db.Column(db.String(50))
    anticipo_pagado = db.Column(db.Boolean)
    descuento_grupo = db.Column(db.Boolean)
    monto_anticipo = db.Column(db.Numeric(10, 2), default=0.00)
    fecha_creacion = db.Column(db.DateTime)

class Reservas_Habitaciones(db.Model):
    __tablename__ = 'Reservas_Habitaciones'
    reserva_habitacion_id = db.Column(db.Integer, primary_key=True)
    reserva_id = db.Column(db.Integer, db.ForeignKey('Reservas.reserva_id'))
    habitacion_id = db.Column(db.Integer, db.ForeignKey('Habitaciones.habitacion_id'))
    precio_por_noche = db.Column(db.Numeric(10, 2), nullable=False)
    noches = db.Column(db.Integer, nullable=False, default=1)
    subtotal = db.Column(db.Numeric(10, 2))
    ocupantes = db.Column(db.Integer, default=1)

class Facturas(db.Model):
    __tablename__ = 'Facturas'
    factura_id = db.Column(db.Integer, primary_key=True)
    reserva_id = db.Column(db.Integer, db.ForeignKey('Reservas.reserva_id'))
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow)
    subtotal_habitacion = db.Column(db.Numeric(10, 2))
    subtotal_servicios = db.Column(db.Numeric(10, 2))
    descuento_aplicado = db.Column(db.Numeric(10, 2))
    anticipo = db.Column(db.Numeric(10, 2))
    impuesto = db.Column(db.Numeric(10, 2))
    total_neto = db.Column(db.Numeric(10, 2))
    saldo_pendiente = db.Column(db.Numeric(10, 2))
    estado_factura = db.Column(db.String(50), default='Pendiente')

class Pagos(db.Model):
    __tablename__ = 'Pagos'
    pago_id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('Facturas.factura_id'))
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    metodo_pago = db.Column(db.String(50), nullable=False)
    fecha_pago = db.Column(db.DateTime, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, db.ForeignKey('Usuarios.usuario_id'))

@login_manager.user_loader
def load_user(user_id):
    return Usuarios.query.get(int(user_id))

def role_required(*roles):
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

@app.route('/')
def index():
    return render_template('index.html')

def _parse_date(value: str):
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except Exception:
        return None

def _discount_rate_for_group(size: int) -> float:
    
    if size >= 5:
        return 0.05
    return 0.0

def _reservation_totals(reserva: 'Reservas'):
    """Compute totals for a reservation from Reservas_Habitaciones and group discount."""
    items = Reservas_Habitaciones.query.filter_by(reserva_id=reserva.reserva_id).all()
    total_sin = sum(float(i.subtotal or 0) for i in items)
    rate = _discount_rate_for_group(reserva.numero_huespedes or 0)
    descuento = round(total_sin * rate, 2)
    total = round(total_sin - descuento, 2)
    return total_sin, descuento, total, int(rate * 100)

def _get_room_types_for_reservation(reserva_id: int):
    """Get room type information for a reservation without showing actual room numbers."""
    items = Reservas_Habitaciones.query.filter_by(reserva_id=reserva_id).all()
    room_types_info = []
    
    for item in items:
        hab = Habitaciones.query.get(item.habitacion_id)
        if hab:
            room_types_info.append({
                'tipo': hab.tipo,
                'capacidad': hab.capacidad,
                'precio_noche': hab.precio_noche,
                'subtotal': item.subtotal,
                'noches': item.noches,
                'ocupantes': item.ocupantes or 1
            })
    
    return room_types_info

@app.route('/disponibilidad')
def disponibilidad():
    checkin_str = request.args.get('checkin')
    checkout_str = request.args.get('checkout')
    num_str = request.args.get('numero_huespedes')
    num_habitaciones_str = request.args.get('numero_habitaciones')

    checkin = _parse_date(checkin_str)
    checkout = _parse_date(checkout_str)
    try:
        numero_huespedes = int(num_str) if num_str is not None else None
        numero_habitaciones = int(num_habitaciones_str) if num_habitaciones_str is not None else None
    except ValueError:
        numero_huespedes = None
        numero_habitaciones = None

    errors = []
    if not checkin or not checkout:
        errors.append('Debes seleccionar fechas válidas.')
    elif checkout <= checkin:
        errors.append('La fecha de salida debe ser posterior a la de entrada.')
    if not numero_huespedes or numero_huespedes < 1:
        errors.append('Indica el número total de personas (al menos 1).')
    if not numero_habitaciones or numero_habitaciones < 1:
        errors.append('Indica el número de habitaciones (al menos 1).')

    if errors:
        for e in errors:
            flash(e)
        return redirect(url_for('index'))

    nights = (checkout - checkin).days

    overlapping_room_ids = db.session.query(Reservas_Habitaciones.habitacion_id) \
        .join(Reservas, Reservas.reserva_id == Reservas_Habitaciones.reserva_id) \
        .filter(and_(Reservas.fecha_salida > checkin, Reservas.fecha_entrada < checkout))

    disponibles = Habitaciones.query \
        .filter(~Habitaciones.habitacion_id.in_(overlapping_room_ids)) \
        .order_by(Habitaciones.tipo, Habitaciones.numero_habitacion) \
        .all()

    room_types = {}
    for h in disponibles:
        if h.tipo not in room_types:
            room_types[h.tipo] = {'count': 0, 'rooms': [], 'sample': None}
        room_types[h.tipo]['count'] += 1
        room_types[h.tipo]['rooms'].append(h)
        if room_types[h.tipo]['sample'] is None:
            room_types[h.tipo]['sample'] = h

    total_capacity_available = sum(h.capacidad for h in disponibles)
    if numero_huespedes and total_capacity_available < numero_huespedes:
        flash(f'Atención: La capacidad total de las habitaciones disponibles ({total_capacity_available} personas) es menor que la cantidad de huéspedes solicitada ({numero_huespedes} personas).')

    discount = _discount_rate_for_group(numero_huespedes)

    return render_template(
        'disponibilidad.html',
        room_types=room_types,
        checkin=checkin,
        checkout=checkout,
        nights=nights,
        numero_huespedes=numero_huespedes,
        numero_habitaciones=numero_habitaciones,
        discount=discount
    )

@app.route('/reservar', methods=['POST'])
def reservar():
    import json
    
    checkin = _parse_date(request.form.get('checkin'))
    checkout = _parse_date(request.form.get('checkout'))
    try:
        numero_huespedes = int(request.form.get('numero_huespedes', '0'))
        numero_habitaciones = int(request.form.get('numero_habitaciones', '0'))
    except ValueError:
        numero_huespedes = 0
        numero_habitaciones = 0
    try:
        monto_anticipo = float(request.form.get('monto_anticipo', '0'))
    except ValueError:
        monto_anticipo = 0.0

    nombre = request.form.get('nombre')
    apellido1 = request.form.get('apellido1')
    apellido2 = request.form.get('apellido2')
    cedula = request.form.get('cedula')
    telefono = request.form.get('telefono')
    correo = request.form.get('correo_electronico')

    if not checkin or not checkout or checkout <= checkin:
        flash('Rango de fechas inválido.')
        return redirect(url_for('index'))
    if not (nombre and apellido1 and cedula and correo):
        flash('Por favor completa los datos obligatorios del huésped.')
        return redirect(url_for('index'))

    nights = (checkout - checkin).days

    selected_rooms = []
    room_index = 0
    while True:
        room_data_str = request.form.get(f'room_{room_index}')
        if not room_data_str:
            break
        try:
            room_data = json.loads(room_data_str)
            selected_rooms.append(room_data)
        except:
            pass
        room_index += 1

    if not selected_rooms:
        flash('Debes seleccionar al menos una habitación.')
        return redirect(url_for('index'))

    # Validate that total occupancy matches requested guests
    total_occupancy = sum(room['occupancy'] for room in selected_rooms)
    if total_occupancy != numero_huespedes:
        flash(f'Error: Ocupación inconsistente. Solicitaste {numero_huespedes} personas pero asignaste {total_occupancy}. Por favor, vuelve a seleccionar las habitaciones.')
        return redirect(url_for('disponibilidad', 
                               checkin=checkin, 
                               checkout=checkout, 
                               numero_huespedes=numero_huespedes,
                               numero_habitaciones=len(selected_rooms)))

    # Validate room availability at submission time
    # Check that none of the selected rooms have overlapping reservations
    overlapping_room_ids = db.session.query(Reservas_Habitaciones.habitacion_id) \
        .join(Reservas, Reservas.reserva_id == Reservas_Habitaciones.reserva_id) \
        .filter(and_(
            Reservas.fecha_salida > checkin, 
            Reservas.fecha_entrada < checkout,
            Reservas.estado_reserva.in_(['Confirmada', 'Check-in', 'Check-out'])
        )).all()
    
    overlapping_ids = {row[0] for row in overlapping_room_ids}
    
    for room_data in selected_rooms:
        if room_data['roomId'] in overlapping_ids:
            habitacion = Habitaciones.query.get(room_data['roomId'])
            flash(f'Lamentablemente, la habitación "{habitacion.tipo}" ya fue reservada mientras completabas el formulario. Por favor, inténtalo de nuevo.')
            return redirect(url_for('disponibilidad', 
                                   checkin=checkin, 
                                   checkout=checkout, 
                                   numero_huespedes=numero_huespedes,
                                   numero_habitaciones=numero_habitaciones))

    huesped = Huespedes.query.filter((Huespedes.cedula == cedula) | (Huespedes.correo_electronico == correo)).first()
    if not huesped:
        huesped = Huespedes(
            nombre=nombre,
            apellido1=apellido1,
            apellido2=apellido2,
            cedula=cedula,
            telefono=telefono,
            correo_electronico=correo,
            fecha_creacion=datetime.utcnow()
        )
        db.session.add(huesped)
        db.session.flush()

    total_selected_guests = sum(room['occupancy'] for room in selected_rooms)
    
    reserva = Reservas(
        huesped_id=huesped.huesped_id,
        fecha_entrada=checkin,
        fecha_salida=checkout,
        numero_huespedes=total_selected_guests,
        estado_reserva='Confirmada',
        anticipo_pagado=(monto_anticipo > 0),
        monto_anticipo=monto_anticipo,
        descuento_grupo=_discount_rate_for_group(total_selected_guests) > 0,
        fecha_creacion=datetime.utcnow()
    )
    db.session.add(reserva)
    db.session.flush()

    total_sin_desc = 0
    room_info_list = []
    
    for room_data in selected_rooms:
        habitacion = Habitaciones.query.get(room_data['roomId'])
        if not habitacion:
            db.session.rollback()
            flash('Una o más habitaciones no fueron encontradas.')
            return redirect(url_for('index'))
        
        subtotal = float(room_data['subtotal'])
        total_sin_desc += subtotal
        
        # Store room info without room number
        room_info_list.append({
            'tipo': habitacion.tipo,
            'capacidad': habitacion.capacidad,
            'precio_noche': float(habitacion.precio_noche),
            'subtotal': subtotal,
            'occupancy': room_data['occupancy']
        })
        
        db.session.add(Reservas_Habitaciones(
            reserva_id=reserva.reserva_id,
            habitacion_id=habitacion.habitacion_id,
            precio_por_noche=habitacion.precio_noche,
            noches=nights,
            subtotal=subtotal,
            ocupantes=room_data['occupancy']
        ))

    rate = _discount_rate_for_group(total_selected_guests)
    descuento = round(total_sin_desc * rate, 2)
    total_con_desc = round(total_sin_desc - descuento, 2)

    try:
        db.session.commit()
        return render_template(
            'reserva_confirmacion.html',
            reserva=reserva,
            huesped=huesped,
            room_info_list=room_info_list,
            nights=nights,
            total_sin_desc=total_sin_desc,
            descuento=descuento,
            total_con_desc=total_con_desc,
            rate=int(rate*100)
        )
    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo completar la reserva: {str(e)}')
        return redirect(url_for('index'))




@app.route('/mis-reservas', methods=['GET', 'POST'])
def mis_reservas():
    reservas = []
    huesped = None
    correo = ''
    cedula = ''
    if request.method == 'POST':
        correo = request.form.get('correo')
        cedula = request.form.get('cedula')
        if not correo or not cedula:
            flash('Debes ingresar correo y cédula para consultar tus reservas.')
            return render_template('mis_reservas.html', reservas=reservas)
        huesped = Huespedes.query.filter_by(correo_electronico=correo, cedula=cedula).first()
        if not huesped:
            flash('No encontramos un huésped con esos datos.')
        else:
            reservas = Reservas.query.filter_by(huesped_id=huesped.huesped_id).order_by(Reservas.reserva_id.desc()).all()
    
    data = []
    for r in reservas:
        room_types = _get_room_types_for_reservation(r.reserva_id)
        total_sin, desc, total, rate = _reservation_totals(r)
        data.append({
            'reserva': r,
            'room_types': room_types,
            'total_sin': total_sin,
            'descuento': desc,
            'total': total,
            'rate': rate
        })
    return render_template('mis_reservas.html', reservas_data=data, correo=correo, cedula=cedula)

@app.route('/mis-reservas/cancelar/<int:reserva_id>', methods=['POST'])
def cancelar_reserva_cliente(reserva_id):
    correo = request.form.get('correo')
    cedula = request.form.get('cedula')
    if not correo or not cedula:
        flash('Faltan datos de verificación para cancelar la reserva.')
        return redirect(url_for('mis_reservas'))
    huesped = Huespedes.query.filter_by(correo_electronico=correo, cedula=cedula).first()
    if not huesped:
        flash('No se pudo verificar tu identidad para cancelar la reserva.')
        return redirect(url_for('mis_reservas'))
    reserva = Reservas.query.get_or_404(reserva_id)
    if reserva.huesped_id != huesped.huesped_id:
        flash('Esta reserva no pertenece a tu cuenta.')
        return redirect(url_for('mis_reservas'))
    
    if reserva.fecha_entrada <= date.today():
        flash('No es posible cancelar una reserva ya iniciada o pasada.')
        return redirect(url_for('mis_reservas'))
    try:
        reserva.estado_reserva = 'Cancelada'
        db.session.commit()
        flash('Tu reserva ha sido cancelada.')
    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo cancelar la reserva: {str(e)}')
    return redirect(url_for('mis_reservas'))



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
    today = date.today()
    
    # Total rooms
    total_rooms = Habitaciones.query.count()
    
    # Currently occupied rooms (Check-in or Check-out status)
    occupied_rooms = db.session.query(Reservas_Habitaciones) \
        .join(Reservas, Reservas.reserva_id == Reservas_Habitaciones.reserva_id) \
        .filter(and_(
            Reservas.estado_reserva.in_(['Check-in', 'Check-out']),
            Reservas.fecha_entrada <= today,
            Reservas.fecha_salida >= today
        )).count()
    
    available_rooms = total_rooms - occupied_rooms
    
    # Check-ins today
    checkins_today = Reservas.query.filter_by(
        fecha_entrada=today,
        estado_reserva='Confirmada'
    ).count()
    
    # Check-outs today
    checkouts_today = Reservas.query.filter_by(
        fecha_salida=today
    ).filter(Reservas.estado_reserva.in_(['Check-in', 'Check-out'])).count()
    
    # Revenue this month
    current_month_start = date(today.year, today.month, 1)
    
    revenue_this_month = db.session.query(db.func.sum(Facturas.total_neto)) \
        .filter(and_(
            Facturas.fecha_emision >= current_month_start,
            Facturas.estado_factura == 'Pagada'
        )).scalar() or 0
    
    # Recent reservations
    recent_reservations = Reservas.query \
        .order_by(Reservas.fecha_creacion.desc()) \
        .limit(5).all()
    
    recent_data = []
    for r in recent_reservations:
        huesped = Huespedes.query.get(r.huesped_id) if r.huesped_id else None
        recent_data.append({
            'reserva': r,
            'huesped': huesped,
            'nights': (r.fecha_salida - r.fecha_entrada).days
        })
    
    # Reservations by status
    status_counts = {}
    for status in ['Confirmada', 'Check-in', 'Check-out', 'Cancelada']:
        count = Reservas.query.filter_by(estado_reserva=status).count()
        status_counts[status] = count
    
    return render_template(
        'gestion_dashboard.html',
        total_rooms=total_rooms,
        occupied_rooms=occupied_rooms,
        available_rooms=available_rooms,
        occupancy_rate=round((occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0, 1),
        checkins_today=checkins_today,
        checkouts_today=checkouts_today,
        revenue_this_month=float(revenue_this_month),
        recent_data=recent_data,
        status_counts=status_counts,
        today=today
    )

@app.route('/gestion/reservas')
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista')
def gestion_reservas():
    estado = request.args.get('estado')
    q = Reservas.query
    if estado:
        q = q.filter_by(estado_reserva=estado)
    reservas = q.order_by(Reservas.fecha_creacion.desc()).all()
    
    data = []
    for r in reservas:
        huesped = Huespedes.query.get(r.huesped_id) if r.huesped_id else None
        total_sin, desc, total, rate = _reservation_totals(r)
        data.append({
            'reserva': r,
            'huesped': huesped,
            'total': total,
            'rate': rate,
            'nights': (r.fecha_salida - r.fecha_entrada).days
        })

    return render_template('reservas.html', reservas_data=data, estado=estado)

@app.route('/gestion/habitaciones')
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista', 'Limpieza')
def gestion_habitaciones():
    habitaciones = Habitaciones.query.order_by(Habitaciones.numero_habitacion.asc()).all()
    return render_template('habitaciones.html', habitaciones=habitaciones)

@app.route('/gestion/habitaciones/crear', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def crear_habitacion():
    numero_habitacion = request.form.get('numero_habitacion', '').strip()
    tipo = request.form.get('tipo', '').strip()
    capacidad = request.form.get('capacidad', '2')
    precio_noche = request.form.get('precio_noche', '0')
    estado = request.form.get('estado', 'Disponible').strip()
    descripcion = request.form.get('descripcion', '').strip()

    
    if not numero_habitacion or not tipo or not estado:
        flash('Número, tipo y estado son obligatorios.')
        return redirect(url_for('gestion_habitaciones'))

    try:
        cap = int(capacidad)
    except ValueError:
        cap = 2

    try:
        
        existente = Habitaciones.query.filter_by(numero_habitacion=numero_habitacion).first()
        if existente:
            flash('Ya existe una habitación con ese número.')
            return redirect(url_for('gestion_habitaciones'))

        nueva = Habitaciones(
            numero_habitacion=numero_habitacion,
            tipo=tipo,
            capacidad=cap,
            precio_noche=precio_noche,
            estado=estado,
            descripcion=descripcion
        )
        db.session.add(nueva)
        db.session.commit()
        flash('Habitación creada correctamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al crear habitación: {str(e)}')
    return redirect(url_for('gestion_habitaciones'))

@app.route('/gestion/habitaciones/editar/<int:habitacion_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def editar_habitacion(habitacion_id):
    hab = Habitaciones.query.get_or_404(habitacion_id)
    numero_habitacion = request.form.get('numero_habitacion', '').strip()
    tipo = request.form.get('tipo', '').strip()
    capacidad = request.form.get('capacidad', '2')
    precio_noche = request.form.get('precio_noche', '0')
    estado = request.form.get('estado', 'Disponible').strip()
    descripcion = request.form.get('descripcion', '').strip()

    
    if not numero_habitacion or not tipo or not estado:
        flash('Número, tipo y estado son obligatorios.')
        return redirect(url_for('gestion_habitaciones'))

    try:
        cap = int(capacidad)
    except ValueError:
        cap = hab.capacidad or 2

    
    existente = Habitaciones.query.filter_by(numero_habitacion=numero_habitacion).first()
    if existente and existente.habitacion_id != hab.habitacion_id:
        flash('Ya existe otra habitación con ese número.')
        return redirect(url_for('gestion_habitaciones'))

    try:
        hab.numero_habitacion = numero_habitacion
        hab.tipo = tipo
        hab.capacidad = cap
        hab.precio_noche = precio_noche
        hab.estado = estado
        hab.descripcion = descripcion
        db.session.commit()
        flash('Habitación actualizada correctamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al actualizar habitación: {str(e)}')
    return redirect(url_for('gestion_habitaciones'))

@app.route('/gestion/habitaciones/eliminar/<int:habitacion_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def eliminar_habitacion(habitacion_id):
    hab = Habitaciones.query.get_or_404(habitacion_id)
    try:
        db.session.delete(hab)
        db.session.commit()
        flash('Habitación eliminada correctamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo eliminar la habitación (puede estar vinculada a reservas): {str(e)}')
    return redirect(url_for('gestion_habitaciones'))

# ========== REPORTES ROUTES ==========

@app.route('/gestion/reportes')
@login_required
@role_required('Administrador', 'Gerente')
def gestion_reportes():
    return render_template('reportes.html')

@app.route('/gestion/reportes/generate', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def generar_reporte():
    report_type = request.form.get('report_type')
    fecha_inicio_str = request.form.get('fecha_inicio')
    fecha_fin_str = request.form.get('fecha_fin')
    formato = request.form.get('formato', 'csv')
    
    fecha_inicio = _parse_date(fecha_inicio_str)
    fecha_fin = _parse_date(fecha_fin_str)
    
    if not fecha_inicio or not fecha_fin:
        flash('Debes seleccionar fechas válidas.')
        return redirect(url_for('gestion_reportes'))
    
    if fecha_fin < fecha_inicio:
        flash('La fecha final debe ser posterior a la fecha inicial.')
        return redirect(url_for('gestion_reportes'))
    
    if report_type == 'ocupacion':
        return generar_reporte_ocupacion(fecha_inicio, fecha_fin, formato)
    elif report_type == 'ingresos':
        return generar_reporte_ingresos(fecha_inicio, fecha_fin, formato)
    else:
        flash('Tipo de reporte no válido.')
        return redirect(url_for('gestion_reportes'))

def generar_reporte_ocupacion(fecha_inicio, fecha_fin, formato):
    """Genera reporte de ocupación de habitaciones"""
    habitaciones = Habitaciones.query.all()
    total_days = (fecha_fin - fecha_inicio).days + 1
    
    report_data = []
    report_data.append({
        'tipo': 'Tipo de Habitación',
        'total_habitaciones': 'Total Habis',
        'dias_ocupados': 'Días Ocupados',
        'dias_disponibles': 'Días Disponibles',
        'porcentaje_ocupacion': '% Ocupación'
    })
    
    for hab_type in set(h.tipo for h in habitaciones):
        rooms_of_type = [h for h in habitaciones if h.tipo == hab_type]
        
        # Count occupied days for this room type
        ocupados = 0
        for room in rooms_of_type:
            room_reservations = db.session.query(Reservas_Habitaciones, Reservas) \
                .join(Reservas, Reservas.reserva_id == Reservas_Habitaciones.reserva_id) \
                .filter(and_(
                    Reservas_Habitaciones.habitacion_id == room.habitacion_id,
                    Reservas.fecha_entrada <= fecha_fin,
                    Reservas.fecha_salida >= fecha_inicio,
                    Reservas.estado_reserva.in_(['Confirmada', 'Check-in', 'Check-out'])
                )).all()
            
            for res_hab, reserva in room_reservations:
                res_start = max(reserva.fecha_entrada, fecha_inicio)
                res_end = min(reserva.fecha_salida, fecha_fin)
                ocupados += (res_end - res_start).days
        
        total_capacity_days = len(rooms_of_type) * total_days
        disponibles = total_capacity_days - ocupados
        porcentaje = round((ocupados / total_capacity_days * 100) if total_capacity_days > 0 else 0, 2)
        
        report_data.append({
            'tipo': hab_type,
            'total_habitaciones': len(rooms_of_type),
            'dias_ocupados': ocupados,
            'dias_disponibles': disponibles,
            'porcentaje_ocupacion': f'{porcentaje}%'
        })
    
    if formato == 'csv':
        return exportar_csv_ocupacion(report_data, fecha_inicio, fecha_fin)
    else:
        return exportar_pdf_ocupacion(report_data, fecha_inicio, fecha_fin)

def generar_reporte_ingresos(fecha_inicio, fecha_fin, formato):
    """Genera reporte de ingresos por período"""
    facturas = Facturas.query \
        .filter(and_(
            Facturas.fecha_emision >= datetime.combine(fecha_inicio, datetime.min.time()),
            Facturas.fecha_emision <= datetime.combine(fecha_fin, datetime.max.time()),
            Facturas.estado_factura == 'Pagada'
        )).all()
    
    report_data = []
    report_data.append({
        'fecha': 'Fecha',
        'reserva_id': 'Reserva ID',
        'huesped': 'Huésped',
        'total': 'Total'
    })
    
    total_ingresos = 0
    for factura in facturas:
        reserva = Reservas.query.get(factura.reserva_id)
        huesped = Huespedes.query.get(reserva.huesped_id) if reserva and reserva.huesped_id else None
        
        total_neto = float(factura.total_neto or 0)
        total_ingresos += total_neto
        
        report_data.append({
            'fecha': factura.fecha_emision.strftime('%d/%m/%Y'),
            'reserva_id': factura.reserva_id,
            'huesped': f"{huesped.nombre} {huesped.apellido1}" if huesped else 'N/A',
            'total': f'${total_neto:.2f}'
        })
    
    # Agregar total
    report_data.append({
        'fecha': 'TOTAL',
        'reserva_id': '',
        'huesped': '',
        'total': f'${total_ingresos:.2f}'
    })
    
    if formato == 'csv':
        return exportar_csv_ingresos(report_data, fecha_inicio, fecha_fin)
    else:
        return exportar_pdf_ingresos(report_data, fecha_inicio, fecha_fin)

def exportar_csv_ocupacion(data, fecha_inicio, fecha_fin):
    """Exporta reporte de ocupación a CSV"""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=['tipo', 'total_habitaciones', 'dias_ocupados', 'dias_disponibles', 'porcentaje_ocupacion'])
    writer.writerows(data)
    
    response = send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
    )
    filename = f'reporte_ocupacion_{fecha_inicio}_{fecha_fin}.csv'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

def exportar_csv_ingresos(data, fecha_inicio, fecha_fin):
    """Exporta reporte de ingresos a CSV"""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=['fecha', 'reserva_id', 'huesped', 'total'])
    writer.writerows(data)
    
    response = send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
    )
    filename = f'reporte_ingresos_{fecha_inicio}_{fecha_fin}.csv'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

def exportar_pdf_ocupacion(data, fecha_inicio, fecha_fin):
    """Exporta reporte de ocupación a PDF"""
    if not REPORTLAB_AVAILABLE:
        flash('ReportLab no está instalado. Usa formato CSV.')
        return redirect(url_for('gestion_reportes'))
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    # Título
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=6,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f'Reporte de Ocupación', title_style))
    elements.append(Paragraph(f'Período: {fecha_inicio.strftime("%d/%m/%Y")} - {fecha_fin.strftime("%d/%m/%Y")}', styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Tabla - Skip header row (first element in data) and convert to strings
    table_data = []
    for i, d in enumerate(data):
        if i == 0:
            # Header row
            table_data.append([str(d['tipo']), str(d['total_habitaciones']), str(d['dias_ocupados']), str(d['dias_disponibles']), str(d['porcentaje_ocupacion'])])
        else:
            # Data rows
            table_data.append([str(d['tipo']), str(d['total_habitaciones']), str(d['dias_ocupados']), str(d['dias_disponibles']), str(d['porcentaje_ocupacion'])])
    
    table = Table(table_data, colWidths=[2*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(table)
    
    doc.build(elements)
    buffer.seek(0)
    
    response = send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
    )
    filename = f'reporte_ocupacion_{fecha_inicio}_{fecha_fin}.pdf'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

def exportar_pdf_ingresos(data, fecha_inicio, fecha_fin):
    """Exporta reporte de ingresos a PDF"""
    if not REPORTLAB_AVAILABLE:
        flash('ReportLab no está instalado. Usa formato CSV.')
        return redirect(url_for('gestion_reportes'))
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    # Título
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=6,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f'Reporte de Ingresos', title_style))
    elements.append(Paragraph(f'Período: {fecha_inicio.strftime("%d/%m/%Y")} - {fecha_fin.strftime("%d/%m/%Y")}', styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Tabla - Convert all values to strings
    table_data = []
    for d in data:
        table_data.append([str(d['fecha']), str(d['reserva_id']), str(d['huesped']), str(d['total'])])
    
    table = Table(table_data, colWidths=[1.2*inch, 1*inch, 2.5*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#70AD47')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFC7CE')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(table)
    
    doc.build(elements)
    buffer.seek(0)
    
    response = send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
    )
    filename = f'reporte_ingresos_{fecha_inicio}_{fecha_fin}.pdf'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response

@app.route('/gestion/reservas/<int:reserva_id>')
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista')
def gestion_reserva_detalle(reserva_id):
    r = Reservas.query.get_or_404(reserva_id)
    huesped = Huespedes.query.get(r.huesped_id) if r.huesped_id else None
    room_types = _get_room_types_for_reservation(r.reserva_id)
    total_sin, desc, total, rate = _reservation_totals(r)
    nights = (r.fecha_salida - r.fecha_entrada).days
    return render_template(
        'gestion_reserva_detalle.html',
        reserva=r,
        huesped=huesped,
        room_types=room_types,
        nights=nights,
        total_sin_desc=total_sin,
        descuento=desc,
        total_con_desc=total,
        rate=rate
    )

@app.route('/gestion/reservas/cancelar/<int:reserva_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def gestion_cancelar_reserva(reserva_id):
    r = Reservas.query.get_or_404(reserva_id)
    if r.fecha_entrada <= date.today():
        flash('No es posible cancelar una reserva ya iniciada o pasada.')
        return redirect(url_for('gestion_reservas'))
    try:
        r.estado_reserva = 'Cancelada'
        db.session.commit()
        flash('Reserva cancelada correctamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo cancelar la reserva: {str(e)}')
    return redirect(url_for('gestion_reservas'))

@app.route('/gestion/reservas/checkin/<int:reserva_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista')
def gestion_checkin_reserva(reserva_id):
    r = Reservas.query.get_or_404(reserva_id)
    
    if r.estado_reserva == 'Cancelada':
        flash('No se puede hacer check-in de una reserva cancelada.')
        return redirect(url_for('gestion_reservas'))
        
    # Check for pending balance
    factura = Facturas.query.filter_by(reserva_id=reserva_id).first()
    if not factura:
        flash('Debe generar la factura antes de hacer check-in.')
        return redirect(url_for('gestion_facturacion', reserva_id=reserva_id))
        
    if factura.saldo_pendiente > 0:
        flash(f'La reserva tiene un saldo pendiente de ${factura.saldo_pendiente}. Debe cancelarlo antes del check-in.')
        return redirect(url_for('ver_factura', factura_id=factura.factura_id))

    try:
        r.estado_reserva = 'Check-in'
        db.session.commit()
        flash('Check-in registrado.')
    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo registrar el check-in: {str(e)}')
    return redirect(url_for('gestion_reservas'))

@app.route('/gestion/reservas/checkout/<int:reserva_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista')
def gestion_checkout_reserva(reserva_id):
    r = Reservas.query.get_or_404(reserva_id)
    
    if r.estado_reserva == 'Cancelada':
        flash('No se puede hacer check-out de una reserva cancelada.')
        return redirect(url_for('gestion_reservas'))
    
    if r.estado_reserva != 'Check-in':
        flash('El check-out solo puede realizarse después del check-in.')
        return redirect(url_for('gestion_reservas'))
    
    # Check for invoice existence
    factura = Facturas.query.filter_by(reserva_id=reserva_id).first()
    if not factura:
        flash('Debe generar la factura antes de hacer check-out.')
        return redirect(url_for('gestion_facturacion'))
    
    # Verify full payment
    if factura.saldo_pendiente > 0:
        flash(f'La reserva tiene un saldo pendiente de ${factura.saldo_pendiente:.2f}. Debe cancelarlo antes del check-out.')
        return redirect(url_for('ver_factura', factura_id=factura.factura_id))
    
    try:
        r.estado_reserva = 'Check-out'
        db.session.commit()
        flash('Check-out registrado. El huésped ha dejado el hotel.')
    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo registrar el check-out: {str(e)}')
    return redirect(url_for('gestion_reservas'))

@app.route('/gestion/consultas')
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista')
def gestion_consultas():
    return render_template('consultas.html')

@app.route('/gestion/facturacion', methods=['GET', 'POST'])
@login_required
@role_required('Administrador', 'Gerente')
def gestion_facturacion():
    reservas = []
    search_query = request.form.get('search_query', '').strip()
    reserva_id_param = request.args.get('reserva_id')  # From check-in redirect
    
    if reserva_id_param:
        # Auto-load the reservation from check-in flow
        try:
            reserva = Reservas.query.get_or_404(int(reserva_id_param))
            reservas = [reserva]
        except:
            pass
    elif request.method == 'POST' and search_query:
        # Search by ID or Guest Name
        reservas = Reservas.query.join(Huespedes).filter(
            or_(
                Reservas.reserva_id == search_query,
                Huespedes.nombre.ilike(f'%{search_query}%'),
                Huespedes.apellido1.ilike(f'%{search_query}%')
            )
        ).all()
    else:
        # Show recent confirmed/checked-out reservations
        reservas = Reservas.query.filter(
            Reservas.estado_reserva.in_(['Confirmada', 'Check-in', 'Check-out'])
        ).order_by(Reservas.fecha_creacion.desc()).limit(20).all()

    data = []
    for r in reservas:
        huesped = Huespedes.query.get(r.huesped_id)
        factura = Facturas.query.filter_by(reserva_id=r.reserva_id).first()
        data.append({
            'reserva': r,
            'huesped': huesped,
            'factura': factura
        })

    return render_template('facturacion.html', reservas_data=data, search_query=search_query, reserva_id_param=reserva_id_param)

@app.route('/gestion/facturacion/generar/<int:reserva_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def generar_factura(reserva_id):
    reserva = Reservas.query.get_or_404(reserva_id)
    
    # Check if invoice already exists
    existing = Facturas.query.filter_by(reserva_id=reserva_id).first()
    if existing:
        flash('La factura para esta reserva ya fue generada.')
        return redirect(url_for('gestion_facturacion'))

    # Calculate totals
    total_sin_desc, descuento_monto, total_con_desc, rate = _reservation_totals(reserva)
    
    # IVA Calculation (13%)
    iva_rate = 0.13
    subtotal_neto = float(total_con_desc)
    impuesto = round(subtotal_neto * iva_rate, 2)
    total_final = round(subtotal_neto + impuesto, 2)
    
    anticipo = float(reserva.monto_anticipo or 0)
    saldo_pendiente = total_final - anticipo

    nueva_factura = Facturas(
        reserva_id=reserva.reserva_id,
        subtotal_habitacion=total_sin_desc,
        subtotal_servicios=0, # Placeholder for future services
        descuento_aplicado=descuento_monto,
        anticipo=anticipo,
        impuesto=impuesto,
        total_neto=total_final,
        saldo_pendiente=saldo_pendiente,
        estado_factura='Emitida'
    )
    
    try:
        db.session.add(nueva_factura)
        db.session.commit()
        flash('Factura generada exitosamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al generar factura: {str(e)}')
        
    return redirect(url_for('gestion_facturacion'))

@app.route('/gestion/facturacion/ver/<int:factura_id>')
@login_required
def ver_factura(factura_id):
    factura = Facturas.query.get_or_404(factura_id)
    reserva = Reservas.query.get(factura.reserva_id)
    huesped = Huespedes.query.get(reserva.huesped_id)
    items = Reservas_Habitaciones.query.filter_by(reserva_id=reserva.reserva_id).all()
    pagos = Pagos.query.filter_by(factura_id=factura_id).order_by(Pagos.fecha_pago.desc()).all()
    
    detalles = []
    for i in items:
        hab = Habitaciones.query.get(i.habitacion_id)
        detalles.append({
            'descripcion': f"Hospedaje - {hab.tipo} ({i.noches} noche{'s' if i.noches != 1 else ''})",
            'cantidad': i.noches,
            'precio_unitario': i.precio_por_noche,
            'total': i.subtotal
        })
        
    return render_template('ver_factura.html', factura=factura, reserva=reserva, huesped=huesped, detalles=detalles, pagos=pagos)

@app.route('/gestion/facturacion/pagar/<int:factura_id>', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista')
def registrar_pago(factura_id):
    factura = Facturas.query.get_or_404(factura_id)
    try:
        monto = Decimal(request.form.get('monto', '0'))
    except:
        monto = Decimal(0)
    metodo = request.form.get('metodo_pago')
    
    if monto <= 0:
        flash('El monto debe ser mayor a 0.')
        return redirect(url_for('ver_factura', factura_id=factura_id))
        
    # Allow a tiny epsilon for float comparison issues if any, but Decimal should be exact
    if monto > factura.saldo_pendiente:
        flash(f'El monto ({monto}) no puede ser mayor al saldo pendiente ({factura.saldo_pendiente}).')
        return redirect(url_for('ver_factura', factura_id=factura_id))
        
    try:
        nuevo_pago = Pagos(
            factura_id=factura.factura_id,
            monto=monto,
            metodo_pago=metodo,
            usuario_id=current_user.usuario_id
        )
        db.session.add(nuevo_pago)
        
        factura.saldo_pendiente -= monto
        if factura.saldo_pendiente <= 0:
            factura.saldo_pendiente = 0
            factura.estado_factura = 'Pagada'
            
        db.session.commit()
        flash('Pago registrado exitosamente.')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al registrar pago: {str(e)}')
        
    return redirect(url_for('ver_factura', factura_id=factura_id))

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
        
        existing_user = Usuarios.query.filter_by(nombre_usuario=nombre_usuario).first()
        if existing_user:
            flash('El nombre de usuario ya existe. Por favor, elige otro.')
            roles = Roles.query.all()
            return render_template('crear_usuario.html', roles=roles)
        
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
    app.run(debug=True, port=5001)