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

    Mediciones_Grafica = Archivo[Archivo["canal"] == Canal]
    print(Mediciones_Grafica)
    
main()