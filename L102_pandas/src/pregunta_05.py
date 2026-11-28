
import pandas as pd

def pregunta_05():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tabla.groupby("c1")["c2"].max().sort_index()

