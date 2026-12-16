# Prompts y respuestas de IA

Los textos de esta actividad se trabajaron con Codex de OpenAI en ChatGPT durante la preparación de la pre-entrega. Las respuestas iniciales se conservan como evidencia del proceso asistido. La modalidad o el plan de acceso utilizado queda sin verificar y esta evidencia no acredita el requisito de versión gratuita. El README definitivo y el borrador de reflexión están pendientes de revisión de Lina Viveros.

## Tarea 1. Revisión de la consulta SQL

### Prompt exacto

> Revisa la Consulta 1 «Vista base del proyecto» de `Entregable5/m5_consultas_joins.sql`, usando el SELECT original y el esquema de `ventas_tech_bd.sql` incluidos en el contexto. Analiza las uniones INNER JOIN, los alias, las columnas explícitas, los tipos y la precisión de cantidad por precio, y el ORDER BY. Propón una versión con las mismas 11 columnas, valores y orden. Identifica posibles índices y explica cómo se comprobarían con el plan real y las estadísticas de SQL Server. Separa las mejoras de mantenimiento de las hipótesis de rendimiento y evita afirmar que el motor se ejecutó.

### Respuesta inicial de IA

Mantendría los tres `INNER JOIN` y la lista explícita de columnas. Las uniones conectan la venta con el cliente y el producto, y el producto con su categoría. Los alias cortos son claros en una consulta de esta extensión. Proyectaría `v.id_cliente` y `v.id_producto` desde `ventas`, ya que los `JOIN` garantizan la igualdad con los identificadores de las dimensiones en cada fila devuelta. Así se ve dónde están las claves de la operación y se conservan los atributos descriptivos de las otras tablas.

Conservaría `v.cantidad * v.precio_unitario`. En SQL Server, `INT` por `DECIMAL(10,2)` se evalúa como `DECIMAL(21,2)`. Un cast a `DECIMAL(10,2)` para el importe limitaría el rango del resultado. Haría explícito `ASC` en ambas columnas del orden para indicar que `id_ventas` desempata las ventas de la misma fecha.

Las claves primarias ya respaldan las búsquedas por identificador en las tablas vinculadas. Con más datos, evaluaría un índice en `ventas(fecha_venta, id_ventas)` si el orden se usa de forma habitual, o índices sobre las claves foráneas si aparecen filtros selectivos. Revisaría operadores, filas, lecturas lógicas, CPU y duración antes de decidir. En una lectura de todas las ventas, un escaneo y un ordenamiento pueden resultar adecuados. La propuesta cambia la presentación del SQL y requiere medición para atribuirle una mejora de rendimiento.

El SELECT propuesto completo está en [01_optimizacion_consulta.sql](../sql/01_optimizacion_consulta.sql), después del original.

## Tarea 2. Hallazgos comerciales

### Prompt exacto

> Eres analista de RetailPro. A partir de las dos salidas verificadas que siguen, redacta exactamente tres hallazgos para el equipo comercial. En cada uno indica las cifras, su importancia y una acción concreta. Trata cada registro como una operación y expresa los importes en la moneda del dataset, que no se especifica. Evita inferir margen, causalidad o tendencias con un único mes. Ten en cuenta que el ranking ordena por facturación.
>
> Resumen mensual (anio, mes, total_facturado, cantidad_pedidos, ticket_promedio):
> 2024 | 3 | 6444.00 | 10 | 644.40
>
> Ranking TOP 5 (id_producto, unidades_vendidas, total_facturado):
> 1 | 3 | 3600.00
> 3 | 3 | 1350.00
> 5 | 3 | 390.00
> 6 | 4 | 380.00
> 2 | 13 | 364.00
>
> Nombres del catálogo para esos IDs: 1 Laptop Pro 15, 3 Monitor 4K 27, 5 SSD Externo 1TB, 6 Teclado Mecánico, 2 Mouse Inalámbrico.

### Respuesta inicial de IA

1. **La facturación observada se concentra en Laptop Pro 15.** Sus 3 unidades generaron 3.600,00 de los 6.444,00 del mes (55,87 %). Su disponibilidad merece seguimiento por su contribución al ingreso observado. Acción: revisar semanalmente el inventario disponible y el plazo de reposición con Compras.
2. **El Mouse Inalámbrico sobresale en volumen dentro del TOP 5.** Vendió 13 unidades y aportó 364,00 (5,65 % de la facturación mensual). Distinguir movimientos de stock e ingresos ayuda a definir qué indicador usar para cada decisión. Acción: registrar semanalmente unidades y quiebres de stock del producto para evaluar su reposición.
3. **Los puestos tercero a quinto están separados por 26,00.** El SSD Externo 1TB facturó 390,00, el Teclado Mecánico 380,00 y el Mouse Inalámbrico 364,00. Una diferencia pequeña puede dar demasiado peso al orden al decidir qué productos reciben visibilidad. Acción: mantener los tres productos en la revisión de surtido y contrastar su posición con más meses antes de reasignar espacios.

## Tarea 3. README

### Prompt exacto

> Redacta una primera versión breve de README.md en español para RetailPro, un proyecto académico de Lina Viveros (Data Analytics, comisión 91075 de Coderhouse) con consultas de ventas de tecnología en SQL Server. Incluye contexto, tablas, forma general de ejecución en SSMS, resultados mensuales verificados y autoría. Usa los datos de marzo de 2024 ya comprobados: 10 operaciones, 6444.00 de facturación y 644.40 de ticket promedio, sin asignar moneda. Usa redacción sobria y sin elementos decorativos. Esta primera versión servirá como base para una revisión de reproducibilidad, modelo de datos y limitaciones.

### Respuesta inicial de IA

La respuesta se conserva íntegra como [README_inicial_IA.md](README_inicial_IA.md). Sus frases se confrontan con el [README definitivo](../../README.md) en el [registro de validación](registro_validacion.md).
