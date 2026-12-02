
import pandas as pd
import os


def pregunta_01():
    # Leer los archivos
    web = pd.read_csv("data/historical_requests_web.csv.gz")
    letter = pd.read_csv("data/historical_requests_letter.csv.gz")

    # Identificar el canal
    web["channel"] = "web"
    letter["channel"] = "letter"

    # Unir los datos y eliminar filas repetidas por canal
    df = pd.concat([web, letter], ignore_index=True)
    df = df.drop_duplicates()

    # Convertir fechas
    df["in_date"] = pd.to_datetime(df["in_date"], errors="coerce")
    df["out_date"] = pd.to_datetime(df["out_date"], errors="coerce")

    # Identificar solicitudes respondidas
    df["answered"] = df["out_date"].notna()

    # Calcular días calendario
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    # Calcular días hábiles posteriores a la entrada, incluyendo la respuesta
    def dias_habiles(fila):
        if pd.isna(fila["out_date"]) or pd.isna(fila["in_date"]):
            return None

        inicio = fila["in_date"].date()
        fin = fila["out_date"].date()

        return len(pd.bdate_range(
            start=inicio + pd.Timedelta(days=1),
            end=fin
        ))

    df["business_days"] = df.apply(dias_habiles, axis=1)

    # Determinar si respondió dentro de los 15 días hábiles
    df["on_time"] = (
        df["answered"] & (df["business_days"] <= 15)
    )

    # Obtener el año de entrada
    df["year"] = df["in_date"].dt.year

    # 1. Resumen por canal
    channel_summary = df.groupby("channel").agg(
        requests=("channel", "size"),
        answered=("answered", "sum"),
        pending=("answered", lambda x: (~x).sum()),
        median_business_days=("business_days", "median"),
        on_time_rate=("on_time", "mean")
    ).reset_index()

    channel_summary = channel_summary[[
        "channel", "requests", "answered", "pending",
        "median_business_days", "on_time_rate"
    ]].sort_values("channel")

    # 2. Resumen por año y canal
    yearly_summary = df.groupby(["year", "channel"]).agg(
        requests=("channel", "size"),
        pending=("answered", lambda x: (~x).sum()),
        on_time_rate=("on_time", "mean")
    ).reset_index()

    yearly_summary = yearly_summary[[
        "year", "channel", "requests", "pending", "on_time_rate"
    ]].sort_values(["year", "channel"])

    # 3. Resumen por día de entrada
    dias = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    entry_day_summary = df.groupby("day_name").agg(
        requests=("day_name", "size"),
        median_calendar_days=("calendar_days", "median"),
        median_business_days=("business_days", "median")
    ).reindex(dias).reset_index()

    entry_day_summary = entry_day_summary[[
        "day_name", "requests",
        "median_calendar_days", "median_business_days"
    ]]

    # Guardar los archivos
    os.makedirs("submission", exist_ok=True)

    channel_summary.to_csv(
        "submission/channel_summary.csv", index=False
    )
    yearly_summary.to_csv(
        "submission/yearly_summary.csv", index=False
    )
    entry_day_summary.to_csv(
        "submission/entry_day_summary.csv", index=False
    )

    return channel_summary, yearly_summary, entry_day_summary

