CREATE DATABASE IF NOT EXISTS gestion_hoteles;
USE gestion_hoteles;

-- ========================================
-- TABLA: Roles
-- ========================================
CREATE TABLE Roles (
  rol_id INT AUTO_INCREMENT PRIMARY KEY,
  nombre_rol VARCHAR(50) UNIQUE NOT NULL,
  descripcion TEXT
);

-- ========================================
-- TABLA: Usuarios
-- ========================================
CREATE TABLE Usuarios (
  usuario_id INT AUTO_INCREMENT PRIMARY KEY,
  nombre_usuario VARCHAR(100) UNIQUE NOT NULL,
  contrasena VARCHAR(255) NOT NULL,
  rol_id INT,
  nombre_completo VARCHAR(255),
  activo BOOLEAN DEFAULT TRUE,
  fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (rol_id) REFERENCES Roles(rol_id)
);

-- ========================================
-- TABLA: Huespedes
-- ========================================
CREATE TABLE Huespedes (
  huesped_id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  apellido1 VARCHAR(100) NOT NULL,
  apellido2 VARCHAR(100),
  cedula VARCHAR(50) UNIQUE NOT NULL,
  telefono VARCHAR(20),
  correo_electronico VARCHAR(255) UNIQUE NOT NULL,
  fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ========================================
-- TABLA: Habitaciones
-- ========================================
CREATE TABLE Habitaciones (
  habitacion_id INT AUTO_INCREMENT PRIMARY KEY,
  numero_habitacion VARCHAR(10) UNIQUE NOT NULL,
  tipo VARCHAR(50) NOT NULL,
  capacidad INT NOT NULL DEFAULT 2,
  precio_noche DECIMAL(10,2) NOT NULL,
  estado VARCHAR(50) NOT NULL DEFAULT 'Disponible',
  descripcion TEXT
);

-- ========================================
-- TABLA: Reservas
-- ========================================
CREATE TABLE Reservas (
  reserva_id INT AUTO_INCREMENT PRIMARY KEY,
  huesped_id INT,
  fecha_entrada DATE NOT NULL,
  fecha_salida DATE NOT NULL,
  numero_huespedes INT NOT NULL,
  tipo_habitacion VARCHAR(50),
  estado_reserva VARCHAR(50) DEFAULT 'Confirmada',
  anticipo_pagado BOOLEAN DEFAULT FALSE,
  descuento_grupo BOOLEAN DEFAULT FALSE,
  fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (huesped_id) REFERENCES Huespedes(huesped_id)
);

-- ========================================
-- TABLA: Reservas_Habitaciones
-- ========================================
CREATE TABLE Reservas_Habitaciones (
  reserva_habitacion_id INT AUTO_INCREMENT PRIMARY KEY,
  reserva_id INT,
  habitacion_id INT,
  precio_por_noche DECIMAL(10,2) NOT NULL,
  noches INT NOT NULL DEFAULT 1,
  subtotal DECIMAL(10,2),
  FOREIGN KEY (reserva_id) REFERENCES Reservas(reserva_id),
  FOREIGN KEY (habitacion_id) REFERENCES Habitaciones(habitacion_id)
);

-- ========================================
-- TABLA: Servicios_Adicionales
-- ========================================
CREATE TABLE Servicios_Adicionales (
  servicio_id INT AUTO_INCREMENT PRIMARY KEY,
  nombre_servicio VARCHAR(255) NOT NULL,
  precio DECIMAL(10,2) NOT NULL,
  categoria VARCHAR(100)
);

-- ========================================
-- TABLA: Consumos
-- ========================================
CREATE TABLE Consumos (
  consumo_id INT AUTO_INCREMENT PRIMARY KEY,
  reserva_id INT,
  servicio_id INT,
  cantidad INT DEFAULT 1,
  fecha_consumo TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  total DECIMAL(10,2),
  registrado_por INT,
  FOREIGN KEY (reserva_id) REFERENCES Reservas(reserva_id),
  FOREIGN KEY (servicio_id) REFERENCES Servicios_Adicionales(servicio_id),
  FOREIGN KEY (registrado_por) REFERENCES Usuarios(usuario_id)
);

-- ========================================
-- TABLA: Facturas
-- ========================================
CREATE TABLE Facturas (
  factura_id INT AUTO_INCREMENT PRIMARY KEY,
  reserva_id INT,
  fecha_emision TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  subtotal_habitacion DECIMAL(10,2),
  subtotal_servicios DECIMAL(10,2),
  descuento_aplicado DECIMAL(10,2),
  anticipo DECIMAL(10,2),
  impuesto DECIMAL(10,2),
  total_neto DECIMAL(10,2),
  saldo_pendiente DECIMAL(10,2),
  estado_factura VARCHAR(50) DEFAULT 'Pendiente',
  FOREIGN KEY (reserva_id) REFERENCES Reservas(reserva_id)
);

-- ========================================
-- TABLA: Pagos
-- ========================================
CREATE TABLE Pagos (
  pago_id INT AUTO_INCREMENT PRIMARY KEY,
  factura_id INT,
  monto DECIMAL(10,2) NOT NULL,
  metodo_pago VARCHAR(50) NOT NULL,
  fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  usuario_id INT,
  FOREIGN KEY (factura_id) REFERENCES Facturas(factura_id),
  FOREIGN KEY (usuario_id) REFERENCES Usuarios(usuario_id)
);

-- ========================================
-- TABLA: Bitacora_Cambios_Manuales
-- ========================================
CREATE TABLE Bitacora_Cambios_Manuales (
  bitacora_id INT AUTO_INCREMENT PRIMARY KEY,
  tabla_afectada VARCHAR(100),
  registro_id INT,
  usuario_id INT,
  fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  descripcion_cambio TEXT,
  FOREIGN KEY (usuario_id) REFERENCES Usuarios(usuario_id)
);

