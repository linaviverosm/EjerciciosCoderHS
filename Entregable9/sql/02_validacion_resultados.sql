USE Ventas_tech_baseDeDatos;
GO

-- Ejecutar en una sesión nueva sobre la carga original sin escrituras concurrentes.
-- Las tablas temporales solo conservan los resultados durante este lote.
SELECT
    v.id_ventas,
    v.fecha_venta,
    c.id_cliente,
    c.nombre AS nombre_cliente,
    c.ciudad AS ciudad_cliente,
    p.id_producto,
    p.nombre_producto,
    cat.nombre_categoria,
    v.cantidad,
    v.precio_unitario,
    v.cantidad * v.precio_unitario AS total_venta
INTO #original
FROM dbo.ventas AS v
INNER JOIN dbo.clientes AS c ON v.id_cliente = c.id_cliente
INNER JOIN dbo.productos AS p ON v.id_producto = p.id_producto
INNER JOIN dbo.categorias AS cat ON p.id_categoria = cat.id_categoria;

SELECT
    v.id_ventas,
    v.fecha_venta,
    v.id_cliente,
    c.nombre AS nombre_cliente,
    c.ciudad AS ciudad_cliente,
    v.id_producto,
    p.nombre_producto,
    cat.nombre_categoria,
    v.cantidad,
    v.precio_unitario,
    v.cantidad * v.precio_unitario AS total_venta
INTO #propuesta
FROM dbo.ventas AS v
INNER JOIN dbo.clientes AS c ON v.id_cliente = c.id_cliente
INNER JOIN dbo.productos AS p ON v.id_producto = p.id_producto
INNER JOIN dbo.categorias AS cat ON p.id_categoria = cat.id_categoria;

SELECT 'Original' AS version_consulta, COUNT_BIG(*) AS filas,
    SUM(cantidad) AS unidades, MIN(total_venta) AS importe_minimo,
    MAX(total_venta) AS importe_maximo, MAX(precio_unitario) AS precio_unitario_maximo,
    SUM(total_venta) AS total_facturado
FROM #original
UNION ALL
SELECT 'Propuesta', COUNT_BIG(*), SUM(cantidad), MIN(total_venta),
    MAX(total_venta), MAX(precio_unitario), SUM(total_venta)
FROM #propuesta;

-- EXCEPT compara las 11 columnas de las tablas temporales.
-- Verificar además que cada clave aparezca una sola vez en ambas versiones.
DECLARE @solo_original BIGINT, @solo_propuesta BIGINT;

SELECT @solo_original = COUNT_BIG(*)
FROM (SELECT * FROM #original EXCEPT SELECT * FROM #propuesta) AS diferencias;

SELECT @solo_propuesta = COUNT_BIG(*)
FROM (SELECT * FROM #propuesta EXCEPT SELECT * FROM #original) AS diferencias;

SELECT @solo_original AS solo_original, @solo_propuesta AS solo_propuesta;

IF @solo_original <> 0 OR @solo_propuesta <> 0
    OR EXISTS (SELECT id_ventas FROM #original GROUP BY id_ventas HAVING COUNT_BIG(*) > 1)
    OR EXISTS (SELECT id_ventas FROM #propuesta GROUP BY id_ventas HAVING COUNT_BIG(*) > 1)
BEGIN
    DROP TABLE #original, #propuesta;
    THROW 50001, 'Las consultas difieren o se repite una clave de venta.', 1;
END;

-- Trazabilidad de importes por venta, con el mismo orden de la consulta original.
SELECT id_ventas, fecha_venta, cantidad, precio_unitario, total_venta
FROM #original
ORDER BY fecha_venta, id_ventas;

DROP TABLE #original, #propuesta;
GO

-- Si se quiere medir rendimiento en SSMS, habilitar el plan real (Ctrl+M)
-- y comparar las dos consultas de 01_optimizacion_consulta.sql en la misma sesión.
-- SET STATISTICS IO ON;
-- SET STATISTICS TIME ON;
-- Ejecutar ambas consultas varias veces con las mismas condiciones.
-- SET STATISTICS TIME OFF;
-- SET STATISTICS IO OFF;
