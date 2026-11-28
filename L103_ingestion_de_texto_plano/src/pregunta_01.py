import pandas as pd
import re

def pregunta_01():
    with open("data/clusters_report.txt", encoding="utf-8") as archivo:
        lineas = archivo.readlines()

    datos = []

    for linea in lineas:
        partes = re.match(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s*(.*)$", linea)

        if partes:
            datos.append({
                "cluster": int(partes.group(1)),
                "cantidad_de_palabras_clave": int(partes.group(2)),
                "porcentaje_de_palabras_clave": float(partes.group(3).replace(",", ".")),
                "principales_palabras_clave": partes.group(4).strip()
            })
        elif datos and linea.strip():
            datos[-1]["principales_palabras_clave"] += " " + linea.strip()

    for fila in datos:
        fila["principales_palabras_clave"] = re.sub(
            r"\s+", " ", fila["principales_palabras_clave"]
        ).rstrip(" .")

    return pd.DataFrame(datos)