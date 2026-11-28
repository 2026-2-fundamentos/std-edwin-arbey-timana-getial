
import pandas as pd

def pregunta_10():
    tabla = pd.read_csv("data/tbl0.tsv", sep="\t")
    return tabla.groupby("c1")["c2"].apply(
        lambda x: ":".join(map(str, sorted(x)))
    ).to_frame()

