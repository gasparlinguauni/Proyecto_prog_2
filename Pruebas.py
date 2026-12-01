import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd

def Limpiador (Archivo):

    Archivo = Archivo[Archivo["potencia_dbm"] != -900]
    Archivo = Archivo[Archivo["potencia_dbm"] <= 0]
    Archivo = Archivo[Archivo["estado_sensor"] == "OK"]
    return Archivo


def main():

    Umbral = -85
    Canal = "C11"
    Archivo = pd.read_csv("espectro.csv")
    
    ## Sirve para poder filtrar unicamente el canal del usuario y luego sacar el total de errores de ese canal.
    Archivo_Canal_usuario = Archivo[Archivo["canal"] == Canal]


    ## Sirve apra filtrar en todo el archivos todas las mediciones invalidas
    Archivo_Mediciones_Error = Archivo_Canal_usuario[Archivo_Canal_usuario["potencia_dbm"] == -999]
    Archivo_Potencia_Invalidas = Archivo_Canal_usuario[Archivo_Canal_usuario["potencia_dbm"] >= 0]
    Archivo_Estado_Desactivado = Archivo_Canal_usuario[Archivo_Canal_usuario["estado_sensor"] != "OK"]
    


    
    ## Aca se crea un archivo que usan el archivo filtrado por el canal del usuario y luego.
    # con valores logicos condiciona el archivo con trus y false.
    Errores_Canal_usuario = (
        (Archivo_Canal_usuario["potencia_dbm"] == -999) |
        (Archivo_Canal_usuario["potencia_dbm"] >= 0) |
        (Archivo_Canal_usuario["estado_sensor"].str.strip().str.upper() != "OK")
    )

    ## Aca se suman todos los valores true para poder dar la cantidad total de errores del canal del usuario
    Total_Errores_Usuario = Errores_Canal_usuario.sum()

    ## Probrar
    #print(Archivo_Mediciones_Error)
    #print(Archivo_Potencia_Invalidas)
    #print(Archivo_Estado_Desactivado)
    #print(Total_Errores_Usuario)


    return Archivo_Mediciones_Error, Archivo_Potencia_Invalidas, Archivo_Estado_Desactivado, Total_Errores_Usuario

    
main()