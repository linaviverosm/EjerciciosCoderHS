"""Reconstruye las consultas del módulo 9 con los INSERT originales y SQLite.

Ejecutar desde la raíz: python Entregable9/evidencias/reconstruir_resultados.py
Agregar --guardar-csv para volver a escribir resultados_consultas.csv.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "ventas_tech_bd.sql"
M4 = ROOT / "actividad4.sql"
M5 = ROOT / "Entregable5/m5_consultas_joins.sql"
SQL = ROOT / "Entregable9/sql"
CSV = Path(__file__).with_name("resultados_consultas.csv")
INSERT = re.compile(r"INSERT INTO (\w+) \(([^)]+)\) VALUES\s*(.*?);", re.S)
ROW = re.compile(r"\(((?:'(?:[^']|'')*'|[^()'])*)\)")
SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE categorias (
    id_categoria INTEGER PRIMARY KEY, nombre_categoria TEXT NOT NULL, descripcion TEXT
);
CREATE TABLE clientes (
    id_cliente INTEGER PRIMARY KEY, nombre TEXT NOT NULL, ciudad TEXT,
    email TEXT UNIQUE, fecha_de_registro TEXT NOT NULL
);
CREATE TABLE productos (
    id_producto INTEGER PRIMARY KEY, nombre_producto TEXT NOT NULL,
    id_categoria INTEGER REFERENCES categorias(id_categoria), precio INTEGER NOT NULL,
    stock INTEGER DEFAULT 0, activo INTEGER DEFAULT 1
);
CREATE TABLE ventas (
    id_ventas INTEGER PRIMARY KEY, id_cliente INTEGER REFERENCES clientes(id_cliente),
    id_producto INTEGER REFERENCES productos(id_producto), cantidad INTEGER NOT NULL,
    precio_unitario INTEGER NOT NULL, fecha_venta TEXT NOT NULL
);
"""


class PromedioCentavos:
    def __init__(self):
        self.total = 0
        self.count = 0

    def step(self, cents):
        if cents is not None:
            self.total += cents
            self.count += 1

    def finalize(self):
        if self.count:
            mean = Decimal(self.total) / self.count
            return int(mean.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        return None


def cargar(db):
    db.executescript(SCHEMA)
    db.create_function("YEAR", 1, lambda date: int(date[:4]))
    db.create_function("MONTH", 1, lambda date: int(date[5:7]))
    db.create_aggregate("AVG_CENTS", 1, PromedioCentavos)
    tables = {}
    for table, raw_columns, values in INSERT.findall(SEED.read_text(encoding="utf-8-sig")):
        columns = raw_columns.split(", ")
        rows = list(csv.reader(ROW.findall(values), quotechar="'", skipinitialspace=True))
        assert not re.sub(r"[\s,]", "", ROW.sub("", values)), table
        assert rows and all(len(row) == len(columns) for row in rows), table
        for row in rows:
            for index, col in enumerate(columns):
                if col in {"precio", "precio_unitario"}:
                    cents = Decimal(row[index]).scaleb(2)
                    assert cents == cents.to_integral_value(), row
                    row[index] = int(cents)
                elif col.startswith("id_") or col in {"stock", "activo", "cantidad"}:
                    row[index] = int(row[index])
        parameters = ", ".join("?" for _ in columns)
        db.executemany(f"INSERT INTO {table} ({raw_columns}) VALUES ({parameters})", rows)
        tables[table] = len(rows)
    assert set(tables) == {"categorias", "clientes", "productos", "ventas"}
    assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    return tables


def consultas(path):
    source = path.read_text(encoding="utf-8-sig")
    return re.findall(r"^SELECT\b.*?;", source, flags=re.M | re.S)


def dialecto(sql):
    sql = sql.removesuffix(";").replace("dbo.", "")
    sql = re.sub(
        r"CAST\(\s*AVG\(cantidad \* precio_unitario\)\s*AS DECIMAL\(10,2\)\s*\)",
        "AVG_CENTS(cantidad * precio_unitario)",
        sql,
    )
    return sql.replace("SELECT TOP 5", "SELECT", 1) + " LIMIT 5" if "TOP 5" in sql else sql


def dinero(cents):
    return f"{Decimal(cents).scaleb(-2):.2f}"


def resumen(rows):
    return {
        "filas": len(rows),
        "unidades": sum(row[8] for row in rows),
        "importe_minimo": dinero(min(row[10] for row in rows)),
        "importe_maximo": dinero(max(row[10] for row in rows)),
        "precio_unitario_maximo": dinero(max(row[9] for row in rows)),
        "total_facturado": dinero(sum(row[10] for row in rows)),
    }


def reconstruir(db):
    counts = cargar(db)
    original, propuesta = consultas(SQL / "01_optimizacion_consulta.sql")
    assert original == consultas(M5)[0]
    detalle_original = db.execute(dialecto(original)).fetchall()
    detalle_propuesta = db.execute(dialecto(propuesta)).fetchall()
    assert detalle_original == detalle_propuesta
    assert len({row[0] for row in detalle_original}) == len(detalle_original)
    assert len(detalle_original) == counts["ventas"]

    # La versión T-SQL de validación debe proyectar las mismas filas.
    for source, expected in zip(consultas(SQL / "02_validacion_resultados.sql"),
                                (detalle_original, detalle_propuesta)):
        snapshot = re.sub(r"^INTO #\w+\n", "", source, flags=re.M)
        assert sorted(db.execute(dialecto(snapshot))) == sorted(expected)

    mensual, ranking = consultas(SQL / "03_consultas_insights.sql")
    mensual_m4, ranking_m4 = consultas(M4)[:2]
    assert mensual_m4.replace("COUNT(id_venta)", "COUNT(id_ventas)") == mensual.replace("dbo.", "")
    assert ranking_m4 == ranking.replace("dbo.", "")
    monthly = db.execute(dialecto(mensual)).fetchall()
    products = db.execute(dialecto(ranking)).fetchall()
    ranked_all = db.execute(dialecto(ranking).removesuffix(" LIMIT 5")).fetchall()
    total = sum(row[2] for row in monthly)
    units = sum(row[1] for row in ranked_all)
    assert total == sum(row[10] for row in detalle_original) == sum(row[2] for row in ranked_all)
    assert units == sum(row[8] for row in detalle_original)
    assert sum(row[3] for row in monthly) == counts["ventas"]
    assert len({row[2] for row in ranked_all}) == len(ranked_all), "Revisar posibles empates"
    names = dict(db.execute("SELECT id_producto, nombre_producto FROM productos"))

    report = {
        "sha256_carga": hashlib.sha256(SEED.read_bytes()).hexdigest(),
        "filas_cargadas": counts,
        "original": resumen(detalle_original),
        "propuesta": resumen(detalle_propuesta),
        "diferencias_en_11_columnas": 0,
        "fecha_inicial": detalle_original[0][1],
        "fecha_final": detalle_original[-1][1],
        "importes_por_id_venta": [(row[0], dinero(row[10])) for row in detalle_original],
        "resumen_mensual": [(y, m, dinero(amount), n, dinero(avg)) for y, m, amount, n, avg in monthly],
        "ranking_completo_control": [(id_, names[id_], n, dinero(amount)) for id_, n, amount in ranked_all],
        "unidades_totales": units,
    }
    return report, monthly, products


def guardar_csv(monthly, products):
    # Un CSV rectangular para dos resultados con columnas distintas.
    with CSV.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["consulta", "anio", "mes", "id_producto", "unidades_vendidas",
                         "total_facturado", "cantidad_pedidos", "ticket_promedio"])
        for year, month, amount, count, ticket in monthly:
            writer.writerow(["resumen_mensual", year, month, "", "", dinero(amount), count, dinero(ticket)])
        for id_, units, amount in products:
            writer.writerow(["ranking_productos", "", "", id_, units, dinero(amount), "", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guardar-csv", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as connection:
        report, monthly, products = reconstruir(connection)
    if args.guardar_csv:
        guardar_csv(monthly, products)
    print(json.dumps(report, ensure_ascii=False, indent=2))
