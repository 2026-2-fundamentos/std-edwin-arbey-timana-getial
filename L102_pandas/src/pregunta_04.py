
import pandas as pd

def pregunta_04():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tabla.groupby("c1")["c2"].mean().sort_index()

