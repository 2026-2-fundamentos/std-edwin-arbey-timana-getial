
import pandas as pd

def pregunta_09():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    tabla["year"] = tabla["c3"].str[:4]
    return tabla

