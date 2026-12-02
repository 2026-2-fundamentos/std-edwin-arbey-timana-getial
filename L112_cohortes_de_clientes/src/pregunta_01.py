
import pandas as pd
import matplotlib.pyplot as plt
import os


def build_cohort_analysis() -> pd.DataFrame:
    # Leer los datos
    df = pd.read_csv("data/sales.csv.gz")

    # Convertir la fecha
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])

    # Obtener el mes de cada compra
    df["order_month"] = df["OrderDate"].dt.to_period("M")

    # Encontrar el mes de la primera compra de cada cliente
    primera_compra = df.groupby("CustomerID")["order_month"].min()
    df["cohort_month"] = df["CustomerID"].map(primera_compra)

    # Calcular los meses transcurridos desde la primera compra
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort_month"].dt.year) * 12
        + df["order_month"].dt.month - df["cohort_month"].dt.month
    )

    # Contar clientes activos por cohorte y período
    resultado = df.groupby(
        ["cohort_month", "period_index"]
    )["CustomerID"].nunique().reset_index(name="active_customers")

    # Calcular el tamaño de cada cohorte
    tamanos = resultado[resultado["period_index"] == 0][
        ["cohort_month", "active_customers"]
    ].rename(columns={"active_customers": "cohort_size"})

    resultado = resultado.merge(tamanos, on="cohort_month")

    # Calcular la tasa de retención
    resultado["retention_rate"] = (
        resultado["active_customers"] / resultado["cohort_size"]
    )

    # Formatear y ordenar la tabla
    resultado["cohort_month"] = resultado["cohort_month"].astype(str)
    resultado = resultado[[
        "cohort_month",
        "period_index",
        "active_customers",
        "cohort_size",
        "retention_rate"
    ]].sort_values(["cohort_month", "period_index"])

    # Crear carpeta de salida
    os.makedirs("submission", exist_ok=True)

    # Guardar CSV
    resultado.to_csv("submission/cohort_retention.csv", index=False)

    # Preparar datos para el mapa de calor
    tabla = resultado.pivot(
        index="cohort_month",
        columns="period_index",
        values="retention_rate"
    )

    # Generar mapa de calor
    plt.figure(figsize=(14, 8))
    plt.imshow(tabla, aspect="auto", cmap="YlGnBu", vmin=0, vmax=1)

    plt.colorbar(label="Retención (%)")
    plt.xticks(range(len(tabla.columns)), tabla.columns)
    plt.yticks(range(len(tabla.index)), tabla.index)

    plt.xlabel("Meses desde la primera compra")
    plt.ylabel("Cohorte")
    plt.title("Retención de clientes por cohorte")

    # Mostrar los valores como porcentajes y dejar vacíos los períodos no observados
    for i in range(len(tabla.index)):
        for j in range(len(tabla.columns)):
            valor = tabla.iloc[i, j]
            if pd.notna(valor):
                plt.text(j, i, f"{valor:.0%}", ha="center", va="center")

    plt.tight_layout()
    plt.savefig("submission/cohort_retention_heatmap.png")
    plt.close()

    return resultado

