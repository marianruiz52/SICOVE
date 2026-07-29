/* 
   PROYECTO SICOVE - MODULO DE INVENTARIO
   Motor: Microsoft SQL Server
   Tablas principales: Inventario y MovimientosInventario */

-- 1. Crear la base de datos si todavía no existe
IF DB_ID(N'SICOVE') IS NULL
BEGIN
    CREATE DATABASE SICOVE;
END;
GO

USE SICOVE;
GO

/*  2. TABLAS BASE */

-- Tabla de categorías de productos
IF OBJECT_ID(N'dbo.Categorias', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Categorias
    (
        IdCategoria     INT IDENTITY(1,1) PRIMARY KEY,
        Nombre          NVARCHAR(80) NOT NULL,
        Descripcion     NVARCHAR(200) NULL,
        Estado          BIT NOT NULL
            CONSTRAINT DF_Categorias_Estado DEFAULT (1),
        FechaRegistro   DATETIME2(0) NOT NULL
            CONSTRAINT DF_Categorias_Fecha DEFAULT (SYSDATETIME()),

        CONSTRAINT UQ_Categorias_Nombre UNIQUE (Nombre)
    );
END;
GO

-- Tabla de productos
IF OBJECT_ID(N'dbo.Productos', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Productos
    (
        IdProducto          INT IDENTITY(1,1) PRIMARY KEY,
        Codigo              NVARCHAR(30) NOT NULL,
        Nombre              NVARCHAR(120) NOT NULL,
        Descripcion         NVARCHAR(250) NULL,
        IdCategoria         INT NULL,
        PrecioCompra        DECIMAL(12,2) NOT NULL,
        PrecioVenta         DECIMAL(12,2) NOT NULL,
        ExistenciaMinima    DECIMAL(12,2) NOT NULL
            CONSTRAINT DF_Productos_ExistenciaMinima DEFAULT (0),
        Estado              BIT NOT NULL
            CONSTRAINT DF_Productos_Estado DEFAULT (1),
        FechaRegistro       DATETIME2(0) NOT NULL
            CONSTRAINT DF_Productos_Fecha DEFAULT (SYSDATETIME()),

        CONSTRAINT UQ_Productos_Codigo UNIQUE (Codigo),
        CONSTRAINT CK_Productos_PrecioCompra CHECK (PrecioCompra >= 0),
        CONSTRAINT CK_Productos_PrecioVenta CHECK (PrecioVenta >= 0),
        CONSTRAINT CK_Productos_ExistenciaMinima CHECK (ExistenciaMinima >= 0),
        CONSTRAINT FK_Productos_Categorias
            FOREIGN KEY (IdCategoria)
            REFERENCES dbo.Categorias(IdCategoria)
    );
END;
GO

/* 3. TABLAS DEL MODULO DE INVENTARIO */

-- Guarda la cantidad disponible de cada producto
IF OBJECT_ID(N'dbo.Inventario', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Inventario
    (
        IdInventario          INT IDENTITY(1,1) PRIMARY KEY,
        IdProducto            INT NOT NULL,
        ExistenciaActual      DECIMAL(12,2) NOT NULL
            CONSTRAINT DF_Inventario_Existencia DEFAULT (0),
        UltimaActualizacion   DATETIME2(0) NOT NULL
            CONSTRAINT DF_Inventario_Fecha DEFAULT (SYSDATETIME()),

        CONSTRAINT UQ_Inventario_Producto UNIQUE (IdProducto),
        CONSTRAINT CK_Inventario_Existencia CHECK (ExistenciaActual >= 0),
        CONSTRAINT FK_Inventario_Productos
            FOREIGN KEY (IdProducto)
            REFERENCES dbo.Productos(IdProducto)
    );
END;
GO

-- Conserva el historial de entradas y salidas
IF OBJECT_ID(N'dbo.MovimientosInventario', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.MovimientosInventario
    (
        IdMovimiento       BIGINT IDENTITY(1,1) PRIMARY KEY,
        IdInventario       INT NOT NULL,
        TipoMovimiento     VARCHAR(10) NOT NULL,
        Cantidad           DECIMAL(12,2) NOT NULL,
        ExistenciaAnterior DECIMAL(12,2) NOT NULL,
        ExistenciaNueva    DECIMAL(12,2) NOT NULL,
        Motivo             NVARCHAR(200) NOT NULL,
        Referencia         NVARCHAR(50) NULL,
        UsuarioRegistro    NVARCHAR(80) NOT NULL,
        FechaMovimiento    DATETIME2(0) NOT NULL
            CONSTRAINT DF_MovimientosInventario_Fecha DEFAULT (SYSDATETIME()),

        CONSTRAINT CK_MovimientosInventario_Tipo
            CHECK (TipoMovimiento IN ('ENTRADA', 'SALIDA')),
        CONSTRAINT CK_MovimientosInventario_Cantidad
            CHECK (Cantidad > 0),
        CONSTRAINT CK_MovimientosInventario_Existencias
            CHECK (ExistenciaAnterior >= 0 AND ExistenciaNueva >= 0),
        CONSTRAINT FK_MovimientosInventario_Inventario
            FOREIGN KEY (IdInventario)
            REFERENCES dbo.Inventario(IdInventario)
    );
END;
GO

/* 4. TRIGGER
   Al crear un producto, se crea automáticamente su inventario
   con existencia inicial igual a cero. */

CREATE OR ALTER TRIGGER dbo.tr_Productos_CrearInventario
ON dbo.Productos
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.Inventario (IdProducto, ExistenciaActual)
    SELECT i.IdProducto, 0
    FROM inserted AS i
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.Inventario AS inv
        WHERE inv.IdProducto = i.IdProducto
    );
END;
GO

/* 5. PROCEDIMIENTO ALMACENADO
   Registra una entrada o salida y actualiza la existencia.*/

CREATE OR ALTER PROCEDURE dbo.sp_RegistrarMovimientoInventario
    @CodigoProducto  NVARCHAR(30),
    @TipoMovimiento  VARCHAR(10),
    @Cantidad        DECIMAL(12,2),
    @Motivo          NVARCHAR(200),
    @Referencia      NVARCHAR(50) = NULL,
    @UsuarioRegistro NVARCHAR(80)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @IdInventario INT;
    DECLARE @ExistenciaAnterior DECIMAL(12,2);
    DECLARE @ExistenciaNueva DECIMAL(12,2);

    IF @Cantidad <= 0
        THROW 50001, 'La cantidad debe ser mayor que cero.', 1;

    SET @TipoMovimiento = UPPER(LTRIM(RTRIM(@TipoMovimiento)));

    IF @TipoMovimiento NOT IN ('ENTRADA', 'SALIDA')
        THROW 50002, 'El tipo de movimiento debe ser ENTRADA o SALIDA.', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        SELECT
            @IdInventario = inv.IdInventario,
            @ExistenciaAnterior = inv.ExistenciaActual
        FROM dbo.Inventario AS inv WITH (UPDLOCK, HOLDLOCK)
        INNER JOIN dbo.Productos AS p
            ON p.IdProducto = inv.IdProducto
        WHERE p.Codigo = @CodigoProducto
          AND p.Estado = 1;

        IF @IdInventario IS NULL
            THROW 50003, 'No se encontró un producto activo con ese código.', 1;

        IF @TipoMovimiento = 'ENTRADA'
            SET @ExistenciaNueva = @ExistenciaAnterior + @Cantidad;
        ELSE
        BEGIN
            IF @Cantidad > @ExistenciaAnterior
                THROW 50004, 'No hay existencia suficiente para realizar la salida.', 1;

            SET @ExistenciaNueva = @ExistenciaAnterior - @Cantidad;
        END;

        UPDATE dbo.Inventario
        SET ExistenciaActual = @ExistenciaNueva,
            UltimaActualizacion = SYSDATETIME()
        WHERE IdInventario = @IdInventario;

        INSERT INTO dbo.MovimientosInventario
        (
            IdInventario,
            TipoMovimiento,
            Cantidad,
            ExistenciaAnterior,
            ExistenciaNueva,
            Motivo,
            Referencia,
            UsuarioRegistro
        )
        VALUES
        (
            @IdInventario,
            @TipoMovimiento,
            @Cantidad,
            @ExistenciaAnterior,
            @ExistenciaNueva,
            @Motivo,
            @Referencia,
            @UsuarioRegistro
        );

        COMMIT TRANSACTION;

        SELECT
            p.Codigo,
            p.Nombre AS Producto,
            @TipoMovimiento AS TipoMovimiento,
            @Cantidad AS CantidadMovida,
            @ExistenciaAnterior AS ExistenciaAnterior,
            @ExistenciaNueva AS ExistenciaActual;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        THROW;
    END CATCH;
END;
GO

/* 6. VISTA PARA CONSULTAR EL INVENTARIO */

CREATE OR ALTER VIEW dbo.vw_InventarioProductos
AS
SELECT
    inv.IdInventario,
    p.IdProducto,
    p.Codigo,
    p.Nombre AS Producto,
    c.Nombre AS Categoria,
    p.PrecioCompra,
    p.PrecioVenta,
    inv.ExistenciaActual,
    p.ExistenciaMinima,
    CASE
        WHEN inv.ExistenciaActual = 0 THEN 'AGOTADO'
        WHEN inv.ExistenciaActual <= p.ExistenciaMinima THEN 'EXISTENCIA BAJA'
        ELSE 'DISPONIBLE'
    END AS EstadoInventario,
    inv.UltimaActualizacion
FROM dbo.Inventario AS inv
INNER JOIN dbo.Productos AS p
    ON p.IdProducto = inv.IdProducto
LEFT JOIN dbo.Categorias AS c
    ON c.IdCategoria = p.IdCategoria;
GO

/* 7. INDICES PARA ACELERAR LAS CONSULTAS */

IF NOT EXISTS
(
    SELECT 1
    FROM sys.indexes
    WHERE name = N'IX_MovimientosInventario_Fecha'
      AND object_id = OBJECT_ID(N'dbo.MovimientosInventario')
)
BEGIN
    CREATE INDEX IX_MovimientosInventario_Fecha
        ON dbo.MovimientosInventario (FechaMovimiento DESC);
END;
GO

IF NOT EXISTS
(
    SELECT 1
    FROM sys.indexes
    WHERE name = N'IX_MovimientosInventario_Inventario_Fecha'
      AND object_id = OBJECT_ID(N'dbo.MovimientosInventario')
)
BEGIN
    CREATE INDEX IX_MovimientosInventario_Inventario_Fecha
        ON dbo.MovimientosInventario (IdInventario, FechaMovimiento DESC);
END;
GO

/* 8. DATOS DE PRUEBA */

IF NOT EXISTS (SELECT 1 FROM dbo.Categorias WHERE Nombre = N'Bebidas')
BEGIN
    INSERT INTO dbo.Categorias (Nombre, Descripcion)
    VALUES (N'Bebidas', N'Productos líquidos para la venta');
END;
GO

IF NOT EXISTS (SELECT 1 FROM dbo.Productos WHERE Codigo = N'PROD-001')
BEGIN
    INSERT INTO dbo.Productos
    (
        Codigo,
        Nombre,
        Descripcion,
        IdCategoria,
        PrecioCompra,
        PrecioVenta,
        ExistenciaMinima
    )
    SELECT
        N'PROD-001',
        N'Agua purificada 600 ml',
        N'Botella individual',
        IdCategoria,
        10.00,
        15.00,
        5.00
    FROM dbo.Categorias
    WHERE Nombre = N'Bebidas';
END;
GO

/* 9. EJEMPLOS DE USO
   Quite los guiones de comentario para ejecutar cada ejemplo.*/

-- Entrada de 20 unidades:
-- EXEC dbo.sp_RegistrarMovimientoInventario
--     @CodigoProducto = N'PROD-001',
--     @TipoMovimiento = 'ENTRADA',
--     @Cantidad = 20,
--     @Motivo = N'Compra al proveedor',
--     @Referencia = N'COMPRA-0001',
--     @UsuarioRegistro = N'administrador';

-- Salida de 3 unidades:
-- EXEC dbo.sp_RegistrarMovimientoInventario
--     @CodigoProducto = N'PROD-001',
--     @TipoMovimiento = 'SALIDA',
--     @Cantidad = 3,
--     @Motivo = N'Venta al cliente',
--     @Referencia = N'VENTA-0001',
--     @UsuarioRegistro = N'vendedor1';

-- Consultar existencias:
SELECT *
FROM dbo.vw_InventarioProductos
ORDER BY Producto;

-- Consultar historial de movimientos:
SELECT
    m.IdMovimiento,
    p.Codigo,
    p.Nombre AS Producto,
    m.TipoMovimiento,
    m.Cantidad,
    m.ExistenciaAnterior,
    m.ExistenciaNueva,
    m.Motivo,
    m.Referencia,
    m.UsuarioRegistro,
    m.FechaMovimiento
FROM dbo.MovimientosInventario AS m
INNER JOIN dbo.Inventario AS inv
    ON inv.IdInventario = m.IdInventario
INNER JOIN dbo.Productos AS p
    ON p.IdProducto = inv.IdProducto
ORDER BY m.FechaMovimiento DESC;
GO
