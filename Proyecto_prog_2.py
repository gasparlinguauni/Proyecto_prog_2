import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd
def main():

    Archivo = pd.read_csv("espectro.csv")
    ##print(Archivo.head())
    Humbral(Archivo)


def Humbral (Archivo):
    estacion = "C01"
    Mediciones_Humbral = Archivo[Archivo["canal"] == estacion]
    print(Mediciones_Humbral)

main()

