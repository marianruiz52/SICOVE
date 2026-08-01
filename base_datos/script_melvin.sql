

USE SICOVE_BD;
GO

-- 16. FACTURAS

IF NOT EXISTS (
    SELECT * FROM sysobjects WHERE name = 'Facturas'
)
CREATE TABLE Facturas (
    IdFactura INT PRIMARY KEY IDENTITY(1,1),
    NumeroFactura VARCHAR(20) NOT NULL UNIQUE,
    IdVenta INT NOT NULL UNIQUE,
    Fecha DATETIME DEFAULT GETDATE(),
    Estado VARCHAR(20) DEFAULT 'Activa',
    FOREIGN KEY (IdVenta) REFERENCES Ventas(IdVenta)
);
GO


-- ============================================================
-- DATOS DE PRUEBA
-- ============================================================

IF NOT EXISTS (SELECT * FROM Proveedores)
INSERT INTO Proveedores (
    Nombre,
    RTN,
    Direccion,
    Telefono,
    Correo
)
VALUES
    ('Distribuidora El Progreso', '08011999123456', 'Col. Kennedy, Tegucigalpa', '2233-4455', 'ventas@progreso.hn'),
    ('Importaciones Rivera',      '05011998654321', 'Barrio Guamilito, SPS',     '2244-5566', 'contacto@rivera.hn'),
    ('Tecno Suministros S. de R.L.', '08012001112233', 'Boulevard Morazan',      '2255-6677', 'info@tecnosuministros.hn');
GO

IF NOT EXISTS (SELECT * FROM Categorias)
INSERT INTO Categorias (NombreCategoria)
VALUES ('Tecnologia'), ('Papeleria');
GO

IF NOT EXISTS (SELECT * FROM Productos)
INSERT INTO Productos (
    Codigo,
    Nombre,
    Descripcion,
    IdCategoria,
    PrecioCompra,
    PrecioVenta
)
VALUES
    ('P001', 'Teclado USB',      'Teclado alambrico',       1,  200.00,  350.00),
    ('P002', 'Mouse Optico',     'Mouse USB',               1,  100.00,  180.00),
    ('P003', 'Monitor 22 pulg.', 'Monitor LED',             1, 2400.00, 3200.00),
    ('P004', 'Resma de papel',   'Papel bond tamano carta', 2,   90.00,  140.00);
GO

INSERT INTO Inventario (
    IdProducto,
    ExistenciaActual,
    ExistenciaMinima
)
SELECT
    P.IdProducto,
    10,
    5
FROM Productos P
WHERE P.IdProducto NOT IN (
    SELECT IdProducto FROM Inventario
);
GO


-- ============================================================
-- CONSULTAS DE COMPROBACION
-- ============================================================

SELECT * FROM Proveedores;
SELECT * FROM Cajas;
SELECT * FROM Compras;
SELECT * FROM Ventas;
SELECT * FROM Facturas;
GO
