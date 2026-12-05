IF DB_ID('Escuela') IS NULL
    CREATE DATABASE Escuela;
GO

USE Escuela;
GO

IF OBJECT_ID('dbo.CLIENTES', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.CLIENTES (
        id_cliente INT PRIMARY KEY IDENTITY(1,1),
        nombre NVARCHAR(100) NOT NULL,
        correo NVARCHAR(120)
    );
END
GO

-- 1. Tabla PRODUCTOS
CREATE TABLE dbo.PRODUCTOS (
    id_producto INT PRIMARY KEY IDENTITY(1,1),
    nombre NVARCHAR(100) NOT NULL,
    precio DECIMAL(10, 2) NOT NULL
);
GO

-- 2. Tabla PEDIDOS (Relación 1 a N con CLIENTES)
CREATE TABLE dbo.PEDIDOS (
    id_pedido INT PRIMARY KEY IDENTITY(1,1),
    fecha DATETIME DEFAULT GETDATE(),
    id_cliente INT,
    FOREIGN KEY (id_cliente) REFERENCES dbo.CLIENTES (id_cliente)
);
GO

-- 3. Tabla DETALLE_PEDIDO (Relación N a 1 con PEDIDOS y PRODUCTOS)
CREATE TABLE dbo.DETALLE_PEDIDO (
    id_pedido INT,
    id_producto INT,
    cantidad INT NOT NULL,
    PRIMARY KEY (id_pedido, id_producto), -- Clave primaria compuesta
    FOREIGN KEY (id_pedido) REFERENCES dbo.PEDIDOS (id_pedido),
    FOREIGN KEY (id_producto) REFERENCES dbo.PRODUCTOS (id_producto)
);
GO