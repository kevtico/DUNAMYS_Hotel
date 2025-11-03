-- Script para configurar el usuario administrador inicial
USE gestion_hoteles;

-- 1. Insertar rol de Administrador si no existe
INSERT IGNORE INTO Roles (nombre_rol, descripcion)
VALUES ('Administrador', 'Acceso completo al sistema');

-- 2. Obtener el ID del rol Administrador
SET @admin_rol_id = (SELECT rol_id FROM Roles WHERE nombre_rol = 'Administrador');

-- 3. Actualizar el usuario 'admin' para asignarle el rol de Administrador
UPDATE Usuarios 
SET rol_id = @admin_rol_id 
WHERE nombre_usuario = 'admin';

-- 4. Insertar otros roles comunes si no existen
INSERT IGNORE INTO Roles (nombre_rol, descripcion) VALUES 
('Recepcionista', 'Personal de recepción - gestión de reservas y facturación'),
('Gerente', 'Supervisión y reportes del hotel'),
('Personal de Limpieza', 'Gestión del estado de habitaciones');

-- Verificar el resultado
SELECT u.usuario_id, u.nombre_usuario, r.nombre_rol 
FROM Usuarios u 
LEFT JOIN Roles r ON u.rol_id = r.rol_id 
WHERE u.nombre_usuario = 'admin';
