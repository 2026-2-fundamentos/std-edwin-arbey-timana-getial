import pandas as pd
import json
import re
import os

def main():
    df = pd.read_csv("data/ventas.csv.gz", dtype=str, keep_default_na=False)

    # Arreglar los nombres de las columnas
    df.columns = [c.replace("\ufeff", "").strip().lower().replace(" ", "_") for c in df.columns]

    requeridas = [
        "supplier_id", "supplier", "country", "city", "purchase_date",
        "amount", "discount", "weight", "units", "unit_price", "contact_email"
    ]

    # Revisar las columnas
    faltantes = sorted(set(requeridas) - set(df.columns))
    inesperadas = sorted(set(df.columns) - set(requeridas))

    # Contar los datos vacíos
    missing = {c: int(df[c].isin(["", "N/A"]).sum()) for c in df.columns}

    # Revisar correos
    correos = df["contact_email"] if "contact_email" in df else []
    invalid_email = sum(
        not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", x)
        for x in correos if x not in ["", "N/A"]
    )

    # Revisar unidades
    unidades = pd.to_numeric(df["units"], errors="coerce") if "units" in df else pd.Series(dtype=float)
    invalid_units = int((unidades.notna() & ((unidades <= 0) | (unidades % 1 != 0))).sum())

    # Revisar proveedores repetidos
    ids = df["supplier_id"] if "supplier_id" in df else pd.Series(dtype=str)
    ids = ids[~ids.isin(["", "N/A"])]
    duplicados = int(ids.duplicated(keep=False).sum())

    # Obtener los países
    paises = sorted(df["country"].unique().tolist()) if "country" in df else []

    reporte = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "missing_required_columns": faltantes,
        "unexpected_columns": inesperadas,
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": duplicados,
        "missing_value_count_by_column": missing,
        "invalid_email_count": int(invalid_email),
        "invalid_unit_count": invalid_units,
        "country_values": paises
    }

    os.makedirs("submission", exist_ok=True)

    with open("submission/data_quality_report.json", "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False)

    return reporte
