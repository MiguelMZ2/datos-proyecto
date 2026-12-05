USE Escuela;
GO

INSERT INTO dbo.CLIENTES (nombre, correo)
VALUES ('Empresa Tech', 'contacto@tech.com');
GO

INSERT INTO dbo.PRODUCTOS (nombre, precio)
VALUES ('Laptop Pro', 1200.00),
       ('Mouse Inalámbrico', 25.50);
GO

INSERT INTO dbo.PEDIDOS (id_cliente)
VALUES (1);
GO

INSERT INTO dbo.DETALLE_PEDIDO (id_pedido, id_producto, cantidad)
VALUES (1, 1, 1),
       (1, 2, 2);
GO