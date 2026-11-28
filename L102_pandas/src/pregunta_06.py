
import pandas as pd

def pregunta_06():
    tabla = pd.read_csv("data/tbl1.tsv", sep="\t")
    return sorted(tabla["c4"].str.upper().unique())

