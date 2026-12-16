# RetailPro

RetailPro es el proyecto integrador de Data Analytics de Coderhouse. Analiza los registros de venta de un comercio de tecnología para responder cuánto se facturó, cómo se distribuyen los ingresos y qué productos destacan por facturación o por unidades vendidas. El objetivo es entregar consultas reproducibles que el equipo comercial pueda interpretar antes de tomar decisiones de surtido y reposición.

## Datos y alcance

La única fuente de datos son los `INSERT` de [`ventas_tech_bd.sql`](ventas_tech_bd.sql). Contiene 4 categorías, 6 productos, 5 clientes y 10 registros de venta fechados del 5 al 15 de marzo de 2024. El repositorio no contiene archivos de datos independientes. Cada registro tiene su propia clave `id_ventas` y corresponde a una operación del ejercicio. El importe de la operación es `cantidad * precio_unitario`, con el precio registrado en la venta.

## Modelo de datos

| Tabla | Clave primaria | Claves foráneas | Campos principales |
| --- | --- | --- | --- |
| `dbo.categorias` | `id_categoria` | — | `nombre_categoria`, `descripcion` |
| `dbo.productos` | `id_producto` | `id_categoria` → `categorias.id_categoria` | `nombre_producto`, `precio`, `stock`, `activo` |
| `dbo.clientes` | `id_cliente` | — | `nombre`, `ciudad`, `email` (único), `fecha_de_registro` |
| `dbo.ventas` | `id_ventas` | `id_cliente` → `clientes.id_cliente`, `id_producto` → `productos.id_producto` | `cantidad`, `precio_unitario`, `fecha_venta` |

Una categoría puede agrupar varios productos. Un producto y un cliente pueden relacionarse con varias ventas. El DDL admite claves foráneas nulas. En la carga original están informadas y referencian registros existentes. La consulta base usa `INNER JOIN`, por lo que su salida se limita a operaciones con coincidencia de cliente, producto y categoría. `cantidad` es `INT`, los precios son `DECIMAL(10,2)` y `fecha_venta` es `DATE`.

## Estructura y scripts

| Archivo o carpeta | Contenido |
| --- | --- |
| [`ventas_tech_bd.sql`](ventas_tech_bd.sql) | Creación de `Ventas_tech_baseDeDatos`, tablas, carga original y consultas de comprobación. |
| [`actividad4.sql`](actividad4.sql) | Resumen mensual, TOP 5 por facturación, clientes recurrentes y productos frente al promedio. El archivo histórico usa `Ventas_Tech_DB` e `id_venta`. |
| [`Entregable5/m5_consultas_joins.sql`](Entregable5/m5_consultas_joins.sql) | Detalle de ventas con `INNER JOIN`, controles con `LEFT JOIN` y consolidación por tramos del mes con `UNION ALL`. |
| [`Entregable9/sql/01_optimizacion_consulta.sql`](Entregable9/sql/01_optimizacion_consulta.sql) | Consulta base original y propuesta de mantenimiento. |
| [`Entregable9/sql/02_validacion_resultados.sql`](Entregable9/sql/02_validacion_resultados.sql) | Comparación de filas, claves e importes y guía de medición en SSMS. |
| [`Entregable9/sql/03_consultas_insights.sql`](Entregable9/sql/03_consultas_insights.sql) | Resumen mensual y TOP 5 compatibles con el esquema original. |
| [`Entregable9/evidencias/`](Entregable9/evidencias) | Prompts, respuestas de IA, primera versión del README, resultados CSV y reconstrucción reproducible. |
| [`Entregable9/documentos/`](Entregable9/documentos) | Informe académico en Word y PDF. |

## Requisitos y ejecución en SSMS

El proyecto usa T-SQL para Microsoft SQL Server. Para ejecutar los scripts se necesita una instancia accesible de SQL Server 2012 o posterior, SQL Server Management Studio (SSMS) y una cuenta autorizada para conectarse. Para la carga inicial se requieren permisos de creación de base y tablas e inserción, con `dbo` como esquema predeterminado. Para consultar una base ya cargada basta con leer las cuatro tablas y poder usar tablas temporales para la validación. Los lotes `GO` se procesan en SSMS.

1. Clona o descarga el repositorio. Abre SSMS y conéctate a la instancia del ejercicio mediante **Motor de base de datos**. Actualiza **Bases de datos** en el Explorador de objetos y verifica si existe `Ventas_tech_baseDeDatos`.
2. Para una carga nueva, abre `ventas_tech_bd.sql` mediante **Archivo > Abrir > Archivo**. Selecciona `master` en la barra de contexto, ejecuta el archivo completo con **F5** y revisa **Mensajes** y **Resultados**. Las cuatro consultas finales deben devolver 4 categorías, 5 clientes, 6 productos y 10 ventas. Si la base del ejercicio ya existe y tiene la carga original, usa esa base y omite el script de creación. Si existe otra base con el mismo nombre, usa una instancia de práctica separada.
3. Abre `Entregable9/sql/03_consultas_insights.sql`, ejecuta el archivo completo con **F5** y revisa las dos grillas. Esta es la versión de las primeras dos consultas del módulo 4 con base e identificador compatibles. Para reproducir las consultas 3 y 4 del archivo histórico, abre `actividad4.sql` en una pestaña, ajusta temporalmente `USE Ventas_Tech_DB` a `USE Ventas_tech_baseDeDatos` e `id_venta` a `id_ventas` y conserva el archivo original sin guardar cambios.
4. Abre `Entregable5/m5_consultas_joins.sql` y ejecuta el archivo completo. La primera grilla muestra el detalle del proyecto. En la columna `canal` de la última consulta las etiquetas corresponden a tramos del calendario.
5. Abre y ejecuta `Entregable9/sql/01_optimizacion_consulta.sql` y luego `Entregable9/sql/02_validacion_resultados.sql` en una sesión sin escrituras concurrentes sobre la carga. Verifica las métricas por versión, los dos contadores de diferencias y, en la última grilla, los importes por venta. Los dos contadores deben dar cero con los datos originales.
6. Para medir rendimiento, en la sesión que ejecuta `01_optimizacion_consulta.sql` activa el plan de ejecución real (**Ctrl+M**) y `SET STATISTICS IO ON` y `SET STATISTICS TIME ON`. Ejecuta ambas consultas varias veces, con los mismos datos y condiciones, y compara lecturas lógicas, CPU, duración y operadores observados. Desactiva las estadísticas con `SET STATISTICS IO OFF` y `SET STATISTICS TIME OFF` al terminar.

La verificación de la pre-entrega se hizo con Python 3 y SQLite en memoria porque el entorno de trabajo carecía de una instancia SQL Server accesible. Para repetirla desde la raíz del repositorio, ejecuta `python Entregable9/evidencias/reconstruir_resultados.py`. Con `--guardar-csv` puedes regenerar el archivo de resultados. El script usa únicamente la biblioteca estándar de Python.

## Resultados verificados

- Marzo de 2024 registra 10 operaciones y 29 unidades, con una facturación de 6.444,00 y un ticket promedio de 644,40 por registro.
- Laptop Pro 15 lidera por facturación con 3.600,00 en 3 unidades, el 55,87 % del total. Monitor 4K 27 ocupa el segundo puesto con 1.350,00 en 3 unidades.
- Mouse Inalámbrico registra el mayor volumen del TOP 5 con 13 unidades y ocupa el quinto puesto por facturación con 364,00.
- Las versiones original y propuesta de la consulta base coincidieron en las 11 columnas de las 10 filas, con un importe máximo de 2.400,00 y un total de 6.444,00. Queda pendiente la medición en SQL Server.

## Calidad y limitaciones

La reconstrucción verificó las claves foráneas, la reconciliación entre el detalle, el resumen mensual y la facturación de los seis productos, y el orden del TOP 5. El quinto producto se reporta según facturación. El sexto queda fuera del ranking y sí forma parte del total mensual. La columna histórica `cantidad_pedidos` cuenta filas de venta, pues el esquema carece de cabecera de pedido.

La cobertura se limita a diez operaciones de un único mes. El dataset carece de moneda explícita, costos, márgenes, devoluciones, histórico de inventario y canales reales. Los importes describen facturación, y la cobertura disponible es insuficiente para estimar rentabilidad, estacionalidad o tendencias.

## Autoría

Lina Viveros. Data Analytics, comisión 91075, Coderhouse. La documentación y la revisión del módulo 9 son propuestas asistidas por Codex de OpenAI, pendientes de revisión y aprobación por la estudiante.
