import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd
import numpy as np

def Limpidor (Archivo):

    Archivo = Archivo[Archivo["potencia_dbm"] != -900]
    Archivo = Archivo[Archivo["potencia_dbm"] <= 0]
    Archivo = Archivo[Archivo["estado_sensor"] != "ok"]
    return Archivo


def Mediciones (Archivo,Canal):

    Mediciones_Grafica = Archivo[Archivo["canal"] == Canal]
    return Mediciones_Grafica



def Umbral(Archivo,Umbral,Canal):

    
    Archivo_filtado = Limpidor(Archivo)

    Archivo_Filtado_Umbral = Archivo_filtado.copy()
    Archivo_Filtado_Umbral = Archivo_filtado[Archivo_filtado["potencia_dbm"] > Umbral]

    Ocupacion = (
    Archivo_Filtado_Umbral.groupby("canal").size()
    / Archivo_filtado.groupby("canal").size()
    ) * 100

    ## El ocupaciones es un arcihvo tipo CSV.
    #  ek primer len son la cantidad de mediciones despues del filtro del canal del usuario.
    #  y el ultimo len es de todas las medicones del canal del usuario antes del filtro

    return Ocupacion,  len(Archivo_filtado[Archivo_filtado["canal"] == Canal]), len(Archivo_Filtado_Umbral[Archivo_Filtado_Umbral["canal"] == Canal])



def Promedio (Archivo, Canal,Cantidad):

    Canal = "C01"
    Archivo["timestamp"] = pd.to_datetime(Archivo["timestamp"])

    Mediciones_estacion = Archivo[Archivo["canal"] == Canal].copy()
    Mediciones_estacion["hora"] = Mediciones_estacion["timestamp"].dt.floor("h")
    Mediciones_estacion["potencia_w"] = 10 ** ((Mediciones_estacion["potencia_dbm"] - 30) / 10) 
    Promedio = (
        Mediciones_estacion
        .groupby("hora")
        .head(Cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
        )
    Mediciones_estacion["potencia_w"] = 10 * np.log10(Mediciones_estacion["potencia_w"]) + 30
    
    return Promedio.tolist()

def main():

    ##Aca van los datos que escoje el usuario
    Archivo = pd.read_csv("espectro.csv")
    Canal_Usuario =  "C01"
    Ventana_Usuario = 5
    Umbral_Usuario = -85

    ## Aca se sacan los valores del canal que se busca graficar
    Mediciones_Graficas = Mediciones(Archivo,Canal_Usuario)
    ##print (Mediciones_Graficas)

    ## aca se saca guarda como lista el promedio de las mediciones con los datos del usuario
    Promedio_Grafica = Promedio(Archivo,Canal_Usuario,Ventana_Usuario)
    ## Para Probar
    # print(Promedio_Grafica)

    Ocupacion_por_canal, Mediciones_limpias, Mediciones_totales = Umbral(Archivo,Umbral_Usuario,Canal_Usuario)
    ## Para Probar
    # print(Ocupacion_por_canal) 
    # print(Mediciones_totales) 
    # print(Mediciones_limpias)
    
    
    

main()
