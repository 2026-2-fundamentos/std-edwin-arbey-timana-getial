
import pandas as pd

def pregunta_13():
    tabla0 = pd.read_csv("data/tbl0.tsv", sep="\t")
    tabla2 = pd.read_csv("data/tbl2.tsv", sep="\t")
    tabla = tabla0.merge(tabla2, on="c0")
    return tabla.groupby("c1")["c5b"].sum().sort_index()

