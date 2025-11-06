#!/usr/bin/env python3
"""
Seed script to create initial roles and admin user.
Run this once after creating the database from gestion_hoteles.sql
"""
from app import app, db, Usuarios, Roles
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        print("🔧 Seeding database...")
        
        # Create default roles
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
                print(f"✅ Created role: {role_data['nombre_rol']}")
            else:
                print(f"ℹ️  Role already exists: {role_data['nombre_rol']}")
        
        db.session.commit()
        
        # Create admin user
        admin_role = Roles.query.filter_by(nombre_rol='Administrador').first()
        admin_user = Usuarios.query.filter_by(nombre_usuario='admin').first()
        
        if admin_user:
            print("ℹ️  Admin user already exists")
        else:
            # Hash the password securely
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
            print("✅ Created admin user")
            print("   Username: admin")
            print("   Password: Admin2025!")
            print("   ⚠️  CHANGE THIS PASSWORD IMMEDIATELY AFTER FIRST LOGIN")
        
        print("\n✅ Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
