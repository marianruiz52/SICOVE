-- ============================================================================
-- TABLA: productos
-- Responsable: (tu nombre)
-- ============================================================================
-- Modelo entidad-relación:
-- La tabla productos se relaciona con categorias de muchos a uno: varios
-- productos pueden pertenecer a una misma categoria, la llave foránea
-- id_categoria apunta a categorias(id_categoria). A la vez, productos es
-- referenciada desde detalle_compras, detalle_ventas y movimientos_inventario
-- (relación de uno a muchos: un producto puede aparecer en muchos detalles
-- de compra/venta y en muchos movimientos de inventario).
-- ============================================================================

--de aqui
USE sicove;
GO

CREATE TABLE productos (
    id_producto INT IDENTITY(1,1) PRIMARY KEY,
    codigo VARCHAR(50) NOT NULL UNIQUE,
    id_categoria INT NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT NULL,
    precio_compra DECIMAL(10,2) NOT NULL CHECK (precio_compra >= 0),
    precio_venta DECIMAL(10,2) NOT NULL CHECK (precio_venta >= 0),
    existencia_actual INT NOT NULL DEFAULT 0 CHECK (existencia_actual >= 0),
    existencia_minima INT NOT NULL DEFAULT 0 CHECK (existencia_minima >= 0),
    estado BIT NOT NULL DEFAULT 1,
    CONSTRAINT FK_productos_categorias FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria)
);
GO
--hasta aqui, es la creación de la tabla

--datos de prueba para poder probar la conexión
INSERT INTO productos (codigo, id_categoria, nombre, descripcion, precio_compra, precio_venta, existencia_actual, existencia_minima) VALUES
    ('PRD001', 1, 'Arroz 1lb', 'Arroz blanco libra', 12.00, 18.00, 100, 10),
    ('PRD002', 1, 'Detergente 1kg', 'Detergente en polvo', 45.00, 65.00, 50, 5),
    ('PRD003', 1, 'Jabón de baño', 'Jabón antibacterial', 8.00, 13.00, 80, 10);
GO
