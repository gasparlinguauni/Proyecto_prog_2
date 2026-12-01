import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd

def Limpidor (Archivo):

    Archivo = Archivo[Archivo["potencia_dbm"] != -900]
    Archivo = Archivo[Archivo["potencia_dbm"] <= 0]
    Archivo = Archivo[Archivo["estado_sensor"] != "ok"]
    return Archivo


def main():

    Canal = "C01"
    Archivo = pd.read_csv("espectro.csv")   
    Archivo = Archivo[Archivo["canal"] == Canal]
    Archivo_Mediciones_Eror = Archivo[Archivo["potencia_dbm"] == -999]
    Archivo_Potencia_Invalidas = Archivo[Archivo["potencia_dbm"] >= 0]
    Archivo_Estado_desaquibado = Archivo[Archivo["estado_sensor"] != "ok"]
    print(Archivo_Mediciones_Eror)
    print("============================================================")
    print(Archivo_Potencia_Invalidas)
    print("============================================================")
    print(Archivo_Estado_desaquibado)
main()
