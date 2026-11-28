
import pandas as pd

def pregunta_08():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    tabla["suma"] = tabla["c0"] + tabla["c2"]
    return tabla

