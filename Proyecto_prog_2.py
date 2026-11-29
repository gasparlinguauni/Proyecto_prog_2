import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd

def Humbral (Archivo,umbral):
    estacion = "C01"

    Mediciones_Humbral_Grafico = Archivo[Archivo["canal"] == estacion]
    Archivo_Humbral = Archivo[Archivo["potencia_dbm"] > umbral]
    Ocupacion_por_estacion = (Archivo_Humbral.groupby("canal").size() /  Archivo.groupby("canal").size()) * 100
   
    return Mediciones_Humbral_Grafico, Ocupacion_por_estacion


def Promedio (Archivo, Canal,Cantidad):

    Canal = "C01"
    Archivo = pd.read_csv("espectro.csv")
    Archivo["timestamp"] = pd.to_datetime(Archivo["timestamp"])

    Mediciones_estacion = Archivo[Archivo["canal"] == Canal].copy()
    Mediciones_estacion["hora"] = Mediciones_estacion["timestamp"].dt.floor("h")

    Promedio = (
        Mediciones_estacion
        .groupby("hora")
        .head(Cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
        )
    
    return Promedio.tolist()

def main():

    Archivo = pd.read_csv("espectro.csv")
    Canal_Usuario =  "C01"
    Ventana_Usuario = 5
    Promedio_Grafica = Promedio(Archivo,Canal_Usuario,Ventana_Usuario)
    print(Promedio_Grafica)
main()

