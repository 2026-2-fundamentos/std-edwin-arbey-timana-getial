
import pandas as pd
import os

def pregunta_01():
    df = pd.read_csv("data/flights_by_carrier_day_hour.csv.gz")

    # 1. Calcular la tasa nacional de demora por hora
    hourly = df.groupby("scheduled_departure_hour").agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum")
    ).reset_index()

    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"] / hourly["operated_flights"]
    )

    # Asegurar que aparezcan todas las horas de 0 a 23
    hourly = hourly.set_index("scheduled_departure_hour").reindex(range(24), fill_value=0)
    hourly.index.name = "scheduled_departure_hour"
    hourly = hourly.reset_index()

    # 2. Calcular los vuelos y demoras observadas por aerolínea y hora
    datos = df.merge(
        hourly[["scheduled_departure_hour", "delay_rate"]],
        on="scheduled_departure_hour"
    )

    datos["expected"] = datos["operated_flights"] * datos["delay_rate"]

    carrier = datos.groupby("reporting_airline").agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum"),
        expected_delayed_flights=("expected", "sum")
    ).reset_index()

    # 3. Calcular tasas y rankings
    carrier = carrier[carrier["operated_flights"] >= 100000].copy()

    carrier["delay_rate"] = (
        carrier["delayed_departure_15_flights"] / carrier["operated_flights"]
    )

    carrier["observed_to_expected_ratio"] = (
        carrier["delayed_departure_15_flights"] / carrier["expected_delayed_flights"]
    )

    carrier["crude_rank"] = carrier["delay_rate"].rank(
        ascending=False, method="min"
    ).astype(int)

    carrier["adjusted_rank"] = carrier["observed_to_expected_ratio"].rank(
        ascending=False, method="min"
    ).astype(int)

    carrier = carrier.sort_values("adjusted_rank")

    # Ordenar las columnas
    carrier = carrier[[
        "reporting_airline",
        "operated_flights",
        "delayed_departure_15_flights",
        "delay_rate",
        "expected_delayed_flights",
        "observed_to_expected_ratio",
        "crude_rank",
        "adjusted_rank"
    ]]

    # Guardar los archivos
    os.makedirs("submission", exist_ok=True)
    hourly.to_csv("submission/hourly_delay_rates.csv", index=False)
    carrier.to_csv("submission/carrier_adjusted_delays.csv", index=False)

    return hourly, carrier

