
import pandas as pd

def pregunta_12():
    tabla = pd.read_csv("data/tbl2.tsv", sep="\t")
    tabla["c5"] = tabla["c5a"] + ":" + tabla["c5b"].astype(str)
    return tabla.groupby("c0")["c5"].apply(
        lambda x: ",".join(sorted(x))
    ).reset_index()

