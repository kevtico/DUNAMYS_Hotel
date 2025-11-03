"""
Script para configurar el usuario administrador inicial
Ejecuta este script para asignar el rol de Administrador al usuario 'admin'
"""

from app import app, db, Roles, Usuarios
from werkzeug.security import generate_password_hash

def setup_admin():
    with app.app_context():
        print("🔧 Configurando roles y usuario administrador...")
        
        # 1. Crear rol de Administrador si no existe
        admin_role = Roles.query.filter_by(nombre_rol='Administrador').first()
        if not admin_role:
            admin_role = Roles(nombre_rol='Administrador')
            db.session.add(admin_role)
            db.session.commit()
            print("✅ Rol 'Administrador' creado")
        else:
            print("ℹ️  Rol 'Administrador' ya existe")
        
        # 2. Crear otros roles comunes
        roles_comunes = [
            'Recepcionista',
            'Gerente', 
            'Personal de Limpieza'
        ]
        
        for rol_nombre in roles_comunes:
            if not Roles.query.filter_by(nombre_rol=rol_nombre).first():
                nuevo_rol = Roles(nombre_rol=rol_nombre)
                db.session.add(nuevo_rol)
                print(f"✅ Rol '{rol_nombre}' creado")
        
        db.session.commit()
        
        # 3. Verificar/crear usuario admin
        admin_user = Usuarios.query.filter_by(nombre_usuario='admin').first()
        
        if not admin_user:
            # Crear usuario admin si no existe
            hashed_password = generate_password_hash('admin')
            admin_user = Usuarios(
                nombre_usuario='admin',
                contrasena=hashed_password,
                rol_id=admin_role.rol_id
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Usuario 'admin' creado con contraseña 'admin'")
        else:
            # Actualizar el rol del usuario admin existente
            admin_user.rol_id = admin_role.rol_id
            db.session.commit()
            print("✅ Usuario 'admin' actualizado con rol de Administrador")
        
        # 4. Mostrar resultado
        print("\n📋 Estado actual:")
        print(f"   Usuario: {admin_user.nombre_usuario}")
        print(f"   Rol: {admin_user.rol.nombre_rol if admin_user.rol else 'Sin rol'}")
        print(f"   ID Usuario: {admin_user.usuario_id}")
        print(f"   ID Rol: {admin_user.rol_id}")
        
        print("\n✨ Configuración completada!")
        print("   Puedes iniciar sesión con:")
        print("   Usuario: admin")
        print("   Contraseña: admin")
        print("\n⚠️  Recuerda cambiar la contraseña después del primer login!")

if __name__ == '__main__':
    setup_admin()
