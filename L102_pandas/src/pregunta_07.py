
import pandas as pd

def pregunta_07():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tabla.groupby("c1")["c2"].sum().sort_index()

