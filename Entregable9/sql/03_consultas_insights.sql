USE Ventas_tech_baseDeDatos;
GO

-- actividad4.sql, consulta 1. Se corrige id_venta por id_ventas.
SELECT
    YEAR(fecha_venta) AS anio,
    MONTH(fecha_venta) AS mes,
    SUM(cantidad * precio_unitario) AS total_facturado,
    COUNT(id_ventas) AS cantidad_pedidos,
    CAST(
        AVG(cantidad * precio_unitario)
        AS DECIMAL(10,2)
    ) AS ticket_promedio
FROM dbo.ventas
GROUP BY
    YEAR(fecha_venta),
    MONTH(fecha_venta)
ORDER BY
    anio, mes;

-- actividad4.sql, consulta 2. Se conserva la selección TOP 5 por facturación.
SELECT TOP 5
    id_producto,
    SUM(cantidad) AS unidades_vendidas,
    SUM(cantidad * precio_unitario) AS total_facturado
FROM dbo.ventas
GROUP BY id_producto
ORDER BY total_facturado DESC;
