--Creacion de Tablas
CREATE DATABASE SICOVE_BD;
GO

USE SICOVE_BD;
GO

-- 1. ROLES
CREATE TABLE Roles (
    IdRol INT PRIMARY KEY IDENTITY(1,1),
    NombreRol VARCHAR(50) NOT NULL UNIQUE
);

-- 2. USUARIOS
CREATE TABLE Usuarios (
    IdUsuario INT PRIMARY KEY IDENTITY(1,1),
    NombreUsuario VARCHAR(50) NOT NULL UNIQUE,
    Clave VARCHAR(255) NOT NULL,
    IdRol INT NOT NULL,
    Estado BIT DEFAULT 1,
    FOREIGN KEY (IdRol) REFERENCES Roles(IdRol)
);

-- 3. CATEGORÍAS
CREATE TABLE Categorias (
    IdCategoria INT PRIMARY KEY IDENTITY(1,1),
    NombreCategoria VARCHAR(100) NOT NULL UNIQUE,
    Estado BIT DEFAULT 1
);

-- 4. PRODUCTOS
CREATE TABLE Productos (
    IdProducto INT PRIMARY KEY IDENTITY(1,1),
    Codigo VARCHAR(20) UNIQUE NOT NULL,
    Nombre VARCHAR(100) NOT NULL,
    Descripcion VARCHAR(255),
    IdCategoria INT NOT NULL,
    PrecioCompra DECIMAL(10,2) NOT NULL,
    PrecioVenta DECIMAL(10,2) NOT NULL,
    Estado BIT DEFAULT 1,
    FOREIGN KEY (IdCategoria) REFERENCES Categorias(IdCategoria)
);

-- 5. PROVEEDORES
CREATE TABLE Proveedores (
    IdProveedor INT PRIMARY KEY IDENTITY(1,1),
    Nombre VARCHAR(100) NOT NULL,
    RTN VARCHAR(20),
    Direccion VARCHAR(255),
    Telefono VARCHAR(20),
    Correo VARCHAR(100),
    Estado BIT DEFAULT 1
);

-- 6. CLIENTES
CREATE TABLE Clientes (
    IdCliente INT PRIMARY KEY IDENTITY(1,1),
    Nombre VARCHAR(100) NOT NULL,
    Identidad VARCHAR(20),
    RTN VARCHAR(20),
    Direccion VARCHAR(255),
    Telefono VARCHAR(20),
    Correo VARCHAR(100),
    Estado BIT DEFAULT 1
);

-- 7. MÉTODOS DE PAGO
CREATE TABLE MetodosPago (
    IdMetodoPago INT PRIMARY KEY IDENTITY(1,1),
    NombreMetodo VARCHAR(50) NOT NULL
);

-- 8. CAJAS
CREATE TABLE Cajas (
    IdCaja INT PRIMARY KEY IDENTITY(1,1),
    FechaApertura DATETIME DEFAULT GETDATE(),
    FechaCierre DATETIME NULL,
    MontoInicial DECIMAL(10,2) NOT NULL,
    MontoFinal DECIMAL(10,2) NULL,
    MontoEsperado DECIMAL(10,2) NULL,
    Diferencia DECIMAL(10,2) NULL,
    Estado VARCHAR(20) DEFAULT 'Abierta' -- Abierta / Cerrada
);

-- 9. COMPRAS
CREATE TABLE Compras (
    IdCompra INT PRIMARY KEY IDENTITY(1,1),
    Fecha DATETIME DEFAULT GETDATE(),
    IdProveedor INT NOT NULL,
    IdUsuario INT NOT NULL,
    Subtotal DECIMAL(10,2) NOT NULL,
    Impuesto DECIMAL(10,2) NOT NULL,
    Total DECIMAL(10,2) NOT NULL,
    Estado VARCHAR(20) DEFAULT 'Completada', -- Completada / Anulada
    FOREIGN KEY (IdProveedor) REFERENCES Proveedores(IdProveedor),
    FOREIGN KEY (IdUsuario) REFERENCES Usuarios(IdUsuario)
);

-- 10. DETALLE DE COMPRAS
CREATE TABLE DetalleCompra (
    IdDetalleCompra INT PRIMARY KEY IDENTITY(1,1),
    IdCompra INT NOT NULL,
    IdProducto INT NOT NULL,
    Cantidad INT NOT NULL,
    PrecioUnitario DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (IdCompra) REFERENCES Compras(IdCompra),
    FOREIGN KEY (IdProducto) REFERENCES Productos(IdProducto)
);

-- 11. VENTAS
CREATE TABLE Ventas (
    IdVenta INT PRIMARY KEY IDENTITY(1,1),
    Fecha DATETIME DEFAULT GETDATE(),
    IdCliente INT NOT NULL,
    IdUsuario INT NOT NULL,
    IdCaja INT NOT NULL,
    IdMetodoPago INT NOT NULL,
    Subtotal DECIMAL(10,2) NOT NULL,
    Descuento DECIMAL(10,2) DEFAULT 0,
    Impuesto DECIMAL(10,2) NOT NULL,
    Total DECIMAL(10,2) NOT NULL,
    Estado VARCHAR(20) DEFAULT 'Completada', -- Completada / Anulada
    FOREIGN KEY (IdCliente) REFERENCES Clientes(IdCliente),
    FOREIGN KEY (IdUsuario) REFERENCES Usuarios(IdUsuario),
    FOREIGN KEY (IdCaja) REFERENCES Cajas(IdCaja),
    FOREIGN KEY (IdMetodoPago) REFERENCES MetodosPago(IdMetodoPago)
);

-- 12. DETALLE DE VENTAS
CREATE TABLE DetalleVenta (
    IdDetalleVenta INT PRIMARY KEY IDENTITY(1,1),
    IdVenta INT NOT NULL,
    IdProducto INT NOT NULL,
    Cantidad INT NOT NULL,
    PrecioUnitario DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (IdVenta) REFERENCES Ventas(IdVenta),
    FOREIGN KEY (IdProducto) REFERENCES Productos(IdProducto)
);

-- 13. INVENTARIO
CREATE TABLE Inventario (
    IdInventario INT PRIMARY KEY IDENTITY(1,1),
    IdProducto INT NOT NULL UNIQUE,
    ExistenciaActual INT NOT NULL DEFAULT 0,
    ExistenciaMinima INT NOT NULL DEFAULT 5,
    FOREIGN KEY (IdProducto) REFERENCES Productos(IdProducto)
);

-- 14. MOVIMIENTOS DE INVENTARIO
CREATE TABLE MovimientosInventario (
    IdMovimiento INT PRIMARY KEY IDENTITY(1,1),
    IdProducto INT NOT NULL,
    TipoMovimiento VARCHAR(20) NOT NULL, -- Entrada / Salida / Ajuste
    Cantidad INT NOT NULL,
    Fecha DATETIME DEFAULT GETDATE(),
    Motivo VARCHAR(255) NULL,
    FOREIGN KEY (IdProducto) REFERENCES Productos(IdProducto)
);

-- 15. MOVIMIENTOS DE CAJA
CREATE TABLE MovimientosCaja (
    IdMovimientoCaja INT PRIMARY KEY IDENTITY(1,1),
    IdCaja INT NOT NULL,
    TipoMovimiento VARCHAR(20) NOT NULL, -- Ingreso / Egreso
    Monto DECIMAL(10,2) NOT NULL,
    Concepto VARCHAR(255) NOT NULL,
    Fecha DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (IdCaja) REFERENCES Cajas(IdCaja)
);
GO


-- DATOS INICIALES 

Use SICOVE_BD;
GO

-- Roles solicitados
INSERT INTO Roles (NombreRol) VALUES ('Administrador'), ('Vendedor'), ('Encargado de Bodega');

-- Métodos de pago habituales
INSERT INTO MetodosPago (NombreMetodo) VALUES ('Efectivo'), ('Tarjeta de Débito/Crédito'), ('Transferencia');

-- Usuario Administrador por defecto (Clave demo: admin123)
INSERT INTO Usuarios (NombreUsuario, Clave, IdRol) 
VALUES ('admin', 'admin123', 1);

-- Cliente Consumidor Final genérico
INSERT INTO Clientes (Nombre, Identidad, RTN, Direccion, Telefono, Correo)
VALUES ('Consumidor Final', '0000-0000-00000', '00000000000000', 'Ciudad', '0000-0000', 'cliente@correo.com');
GO

