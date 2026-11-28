
import pandas as pd

def pregunta_11():
    tabla = pd.read_csv("data/tbl1.tsv", sep="\t")
    return tabla.groupby("c0")["c4"].apply(
        lambda x: ",".join(sorted(x))
    ).reset_index()

