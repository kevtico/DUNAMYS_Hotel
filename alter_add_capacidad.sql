USE gestion_hoteles;

ALTER TABLE Habitaciones
  ADD COLUMN capacidad INT NOT NULL DEFAULT 2 AFTER tipo;
