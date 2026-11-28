import pandas as pd
from pathlib import Path

def pregunta_01():
    for division in ["train", "test"]:
        datos = []

        for sentimiento in ["negative", "neutral", "positive"]:
            carpeta = Path("data") / division / sentimiento

            for archivo in sorted(carpeta.glob("*.txt")):
                frase = archivo.read_text(encoding="utf-8").strip()
                datos.append({
                    "phrase": frase,
                    "target": sentimiento
                })

        df = pd.DataFrame(datos)
        Path("submission").mkdir(exist_ok=True)
        df.to_csv(f"submission/{division}_dataset.csv", index=False)

    return None
