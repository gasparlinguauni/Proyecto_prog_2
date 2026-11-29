import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd


def main():
    Archivo = pd.read_csv("espectro.csv")
    canal = "C01"
    
    Archivo["timestamp"] = pd.to_datetime(Archivo["timestamp"])

    cantidad = 10

    Mediciones_estacion = Archivo[Archivo["canal"] == canal].copy()
    Mediciones_estacion["hora"] = Mediciones_estacion["timestamp"].dt.floor("h")

    Promedio = (
        Mediciones_estacion
        .groupby("hora")
        .head(cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
        )
    print (Promedio.tolist())
    
    
main()