from app import app, db, Reservas

with app.app_context():
    reservas = Reservas.query.order_by(Reservas.fecha_creacion.desc()).limit(5).all()
    print(f"Found {len(reservas)} reservations.")
    for r in reservas:
        print(f"ID: {r.reserva_id}, Status: {r.estado_reserva}, Created: {r.fecha_creacion}, Guest ID: {r.huesped_id}")
