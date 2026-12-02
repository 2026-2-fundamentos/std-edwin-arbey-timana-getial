
import pandas as pd
import glob
import os


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    # Buscar los diez archivos comprimidos
    archivos = glob.glob("data/bank-marketing-campaing-*.csv.gz")

    # Leer y unir todos los archivos
    datos = pd.concat([pd.read_csv(archivo) for archivo in archivos], ignore_index=True)

    # Crear tabla de clientes
    client = datos[[
        "client_id", "age", "job", "marital", "education",
        "credit_default", "mortgage"
    ]].copy()

    client["job"] = client["job"].str.replace(".", "", regex=False)
    client["job"] = client["job"].str.replace("-", "_", regex=False)

    client["education"] = client["education"].str.replace(".", "_", regex=False)
    client["education"] = client["education"].replace("unknown", pd.NA)

    client["credit_default"] = (client["credit_default"] == "yes").astype(int)
    client["mortgage"] = (client["mortgage"] == "yes").astype(int)

    # Crear tabla de campañas
    campaign = datos[[
        "client_id", "number_contacts", "contact_duration",
        "previous_campaign_contacts", "previous_outcome",
        "campaign_outcome", "month", "day"
    ]].copy()

    campaign["previous_outcome"] = (campaign["previous_outcome"] == "success").astype(int)
    campaign["campaign_outcome"] = (campaign["campaign_outcome"] == "yes").astype(int)

    # Crear la fecha del último contacto
    meses = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04",
        "may": "05", "jun": "06", "jul": "07", "aug": "08",
        "sep": "09", "oct": "10", "nov": "11", "dec": "12"
    }

    fechas = "2022-" + campaign["month"].map(meses) + "-" + campaign["day"].astype(str).str.zfill(2)
    campaign["last_contact_date"] = pd.to_datetime(fechas).dt.strftime("%Y-%m-%d")

    campaign = campaign.drop(columns=["month", "day"])

    # Crear tabla económica
    economics = datos[[
        "client_id", "cons_price_idx", "euribor_three_months"
    ]].copy()

    # Guardar los tres archivos
    os.makedirs("submission", exist_ok=True)

    client.to_csv("submission/client.csv", index=False)
    campaign.to_csv("submission/campaign.csv", index=False)
    economics.to_csv("submission/economics.csv", index=False)

    # Retornar las tres tablas
    return client, campaign, economics

