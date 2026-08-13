-- 1. Creación de la tabla Categorias
CREATE TABLE categorias (
    id INT PRIMARY KEY AUTO_INCREMENT, -- En PostgreSQL usar: id SERIAL PRIMARY KEY
    nombre_categoria VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT
);

-- 2. Creación de la tabla Usuarios
CREATE TABLE usuarios (
    id INT PRIMARY KEY AUTO_INCREMENT, -- En PostgreSQL usar: id SERIAL PRIMARY KEY
    nombre VARCHAR(150) NOT NULL,
    correo VARCHAR(150) NOT NULL UNIQUE,
    rol VARCHAR(50) NOT NULL
);

-- 3. Creación de la tabla Tickets
CREATE TABLE tickets (
    id INT PRIMARY KEY AUTO_INCREMENT, -- En PostgreSQL usar: id SERIAL PRIMARY KEY
    usuario_id INT NOT NULL,
    titulo VARCHAR(200) NOT NULL,
    descripcion TEXT NOT NULL,
    categoria_id INT NOT NULL,
    prioridad VARCHAR(50) NOT NULL, 
    estado VARCHAR(50) NOT NULL DEFAULT 'Abierto', 
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Restricciones de integridad referencial
    CONSTRAINT fk_ticket_usuario FOREIGN KEY (usuario_id) 
        REFERENCES usuarios(id) 
        ON DELETE CASCADE 
        ON UPDATE CASCADE,
        
    CONSTRAINT fk_ticket_categoria FOREIGN KEY (categoria_id) 
        REFERENCES categorias(id) 
        ON DELETE RESTRICT 
        ON UPDATE CASCADE
);

-- ==========================================
-- INSERCIÓN DE DATOS DE PRUEBA
-- ==========================================

-- Insertar 3 categorías básicas
INSERT INTO categorias (nombre_categoria, descripcion) VALUES
('Soporte Técnico', 'Problemas con hardware, software de escritorio (ArcGIS, AutoCAD) y conectividad.'),
('Facturación', 'Consultas sobre pagos, renovación de licencias de software y cobros.'),
('Accesos', 'Gestión de credenciales, VPN y permisos a bases de datos o sistemas de catastro.');

-- Insertar 2 usuarios de prueba
INSERT INTO usuarios (nombre, correo, rol) VALUES
('Ing. Topógrafo', 'usuario.campo@empresa.com', 'Usuario Final'),
('Admin Sistemas', 'admin.it@empresa.com', 'Administrador');

-- Insertar tickets de prueba asignados al primer usuario
INSERT INTO tickets (usuario_id, titulo, descripcion, categoria_id, prioridad, estado) VALUES
(1, 'Error de licencia en software GIS', 'No puedo inicializar el software de mapas, indica que el servidor de licencias no responde.', 1, 'Alta', 'Abierto'),
(1, 'Permisos para servidor de cartografía', 'Necesito acceso de lectura a la base de datos de parcelas urbanas para el nuevo proyecto.', 3, 'Media', 'En Progreso');