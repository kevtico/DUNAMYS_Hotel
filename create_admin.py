#!/usr/bin/env python3
from app import app, db, Usuarios, Roles
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        print("Inicializando base de datos...")
        
        roles_data = [
            {'nombre_rol': 'Administrador', 'descripcion': 'Administrador del sistema'},
            {'nombre_rol': 'Recepcionista', 'descripcion': 'Personal de recepción'},
            {'nombre_rol': 'Gerente', 'descripcion': 'Gerente del hotel'},
        ]
        
        for role_data in roles_data:
            existing = Roles.query.filter_by(nombre_rol=role_data['nombre_rol']).first()
            if not existing:
                role = Roles(
                    nombre_rol=role_data['nombre_rol'],
                    descripcion=role_data['descripcion']
                )
                db.session.add(role)
                print(f"Rol creado: {role_data['nombre_rol']}")
            else:
                print(f"Rol ya existe: {role_data['nombre_rol']}")
        
        db.session.commit()
        
        admin_role = Roles.query.filter_by(nombre_rol='Administrador').first()
        admin_user = Usuarios.query.filter_by(nombre_usuario='admin').first()
        
        if admin_user:
            print("Usuario admin ya existe")
        else:
            hashed_pw = generate_password_hash('Admin2025!', method='pbkdf2:sha256')
            
            admin_user = Usuarios(
                nombre_usuario='admin',
                contrasena=hashed_pw,
                rol_id=admin_role.rol_id,
                nombre_completo='Administrador del Sistema',
                activo=True
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Usuario admin creado exitosamente")
            print("Usuario: admin")
            print("Contraseña: Admin2025!")
        
        print("\nBase de datos inicializada correctamente")

if __name__ == '__main__':
    seed_database()
