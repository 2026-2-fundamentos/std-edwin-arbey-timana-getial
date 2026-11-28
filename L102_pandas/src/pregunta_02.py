
import pandas as pd

def pregunta_02():
    return len(pd.read_csv("data/tbl0.tsv", sep="\t").columns)
