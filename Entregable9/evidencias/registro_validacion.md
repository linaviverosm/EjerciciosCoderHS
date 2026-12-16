# Registro de validación de RetailPro

## Fuentes de la pre-entrega

| Fuente | Uso |
| --- | --- |
| [`ventas_tech_bd.sql`](../../ventas_tech_bd.sql) | DDL y únicos registros utilizados. Cuatro bloques `INSERT` con 4 categorías, 5 clientes, 6 productos y 10 ventas. |
| [`actividad4.sql`](../../actividad4.sql) | Consulta 1, resumen ejecutivo mensual. Consulta 2, TOP 5 de productos por facturación. |
| [`Entregable5/m5_consultas_joins.sql`](../../Entregable5/m5_consultas_joins.sql) | Consulta 1, «Vista base del proyecto (INNER JOIN)». |

El árbol original tenía esos tres archivos, sin README ni dataset separado. El punto de partida fue `c4f2ca0`. El SHA-256 del archivo de carga leído en la copia local fue `741df7bfc46b65e09ed63d1da6fbe6a55296e5574a2241b2593ee96bf1fa010a`. Este hash corresponde a los bytes locales y puede cambiar con la conversión de finales de línea en Git.

## Reconstrucción y controles

Se comprobó que el entorno carecía de `sqlcmd`, de servicios o procesos de SQL Server, de una instancia registrada de SQL Server o LocalDB y de un listener local en el puerto 1433. Tampoco se proporcionó conexión a una instancia remota. La ejecución registrada corresponde a Python 3 y SQLite en memoria. El script conserva las filas de origen, aplica las claves primarias y foráneas del modelo y representa los importes como centavos enteros para el cálculo. Adapta el dialecto SQL (`dbo`, funciones de fecha, `TOP` y promedio con redondeo a centavos) y ejecuta los SELECT originales o sus equivalentes T-SQL revisados. El promedio del conjunto observado es exacto al centavo.

```powershell
python Entregable9/evidencias/reconstruir_resultados.py
python Entregable9/evidencias/reconstruir_resultados.py --guardar-csv
```

La primera línea verifica y muestra los resultados. La segunda vuelve a escribir [resultados_consultas.csv](resultados_consultas.csv), en UTF-8, con separador coma y punto decimal. El campo `consulta` identifica cada salida. Una celda vacía indica que el campo pertenece a la otra consulta.

Se verificó la igualdad ordenada de las 11 columnas de la consulta del módulo 5 y su propuesta, además de la unicidad de `id_ventas`. Las filas de control de `02_validacion_resultados.sql` también se contrastaron en la reconstrucción. Cada consulta devolvió 10 filas, 29 unidades, un importe mínimo de 120,00, un importe máximo de 2.400,00, un precio unitario máximo de 1.200,00 y una facturación total de 6.444,00. Desde la venta 1 hasta la 10, los importes fueron 2.400,00; 140,00; 450,00; 240,00; 390,00; 380,00; 1.200,00; 224,00; 120,00 y 900,00. La venta 1 tiene el importe máximo y corresponde a dos unidades de Laptop Pro 15.

La consulta 1 del módulo 4 se adapta a `Ventas_tech_baseDeDatos` y `COUNT(id_ventas)`. La consulta 2 conserva su agrupación y criterio de orden. Los cinco productos publicados en el ranking aportan 6.084,00. El sexto, Auriculares BT Pro (ID 4), aporta 360,00 en 3 unidades. La suma reconcilia con 6.444,00 y el ticket promedio es 6.444,00 ÷ 10 = 644,40. La cuota de Laptop Pro 15 es 3.600,00 ÷ 6.444,00 = 55,87 %. La del Mouse Inalámbrico es 364,00 ÷ 6.444,00 = 5,65 %.

La ejecución de los lotes en SQL Server, el plan real de ejecución y las mediciones de lecturas, CPU y duración quedan pendientes. Para la revisión de tipos se aplicó la regla de multiplicación de `INT` por `DECIMAL(10,2)` de [Microsoft Learn](https://learn.microsoft.com/es-mx/sql/t-sql/data-types/precision-scale-and-length-transact-sql?view=sql-server-ver17).

Los tres archivos de `Entregable9/sql` pasaron la comprobación sintáctica local con Microsoft ScriptDom en modo T-SQL de SQL Server 2012, con cero errores de parseo. Este control verifica sintaxis y la reconstrucción contrasta la lógica con los datos originales. La ejecución en el motor y la medición siguen pendientes.

## Cambios verificables del README

Los fragmentos se pueden buscar literalmente en los archivos [inicial](README_inicial_IA.md) y [definitivo](../../README.md). Los cambios son propuestas asistidas por Codex, pendientes de revisión de la estudiante.

| Versión inicial generada por IA | Versión definitiva | Justificación del cambio |
| --- | --- | --- |
| «El análisis utiliza las tablas de ventas, clientes, productos y categorías.» | «El DDL admite claves foráneas nulas.» El nuevo apartado `Modelo de datos` enumera las cuatro PK y las tres FK. | Permite comprobar la cardinalidad y entender el alcance del `INNER JOIN`. |
| «Ejecuta primero el script que crea y carga la base y luego las consultas.» | «Esta es la versión de las primeras dos consultas del módulo 4 con base e identificador compatibles.» El paso 3 identifica `Entregable9/sql/03_consultas_insights.sql` y la forma de ejecutar los bloques históricos en SSMS. | Evita el error de base de datos y de columna al usar el DDL original. |
| «El ranking permite identificar los productos con mayor facturación.» | «Mouse Inalámbrico registra el mayor volumen del TOP 5 con 13 unidades y ocupa el quinto puesto por facturación con 364,00.» | Incorpora dos indicadores verificables que explican posiciones comerciales distintas. |
| «Los resultados describen el periodo disponible.» | «La cobertura se limita a diez operaciones de un único mes.» La versión definitiva explicita la ausencia de moneda, costos, devoluciones y series para estimar tendencias. | Acota el uso de las cifras a un análisis descriptivo. |

## GitHub y revisión pendiente

El remoto `origin` coincide con el [repositorio público de Lina Viveros](https://github.com/linaviverosm/EjerciciosCoderHS) y la rama predeterminada es `main`. La primera prueba de publicación requirió credenciales de GitHub. Tras el acceso posterior, se comprobó por la API pública de GitHub que el [README definitivo](https://github.com/linaviverosm/EjerciciosCoderHS#readme) está disponible en `main`, en el commit `fbceb7a`. Su identificador de objeto coincide con el archivo local.

La carpeta `Entregable9` se preparó para un commit posterior bajo el nombre de Git `Lina Viveros`, configurado únicamente en este repositorio. El README y la reflexión siguen pendientes de aprobación académica de Lina Viveros.

## Control de entrega

El informe se abrió y exportó desde Microsoft Word. Se inspeccionaron las siete páginas renderizadas del PDF en A4, con numeración, código legible, tablas completas y enlaces negros. Ambos archivos están por debajo de 10 MB. `git status` y `git diff` comprobaron el alcance de la entrega y la integridad de los tres archivos de las actividades anteriores.
