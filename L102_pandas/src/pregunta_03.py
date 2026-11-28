
import pandas as pd

def pregunta_03():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tabla["c1"].value_counts().sort_index()


