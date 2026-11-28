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

    

    
    return Mediciones_Humbral_Grafico, Ocupacion_por_estacion

def main():

    Archivo = pd.read_csv("espectro.csv")
    ##print(Archivo.head())
    umbral = -85
    Mediciones_Humbral_Grafico, Ocupa_por_estacion = Humbral(Archivo,umbral)
    print(Mediciones_Humbral_Grafico)
    print(Ocupa_por_estacion)

main()

