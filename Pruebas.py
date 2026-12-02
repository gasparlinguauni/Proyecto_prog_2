import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd

def Limpiador (Archivo):

    Archivo = Archivo[Archivo["potencia_dbm"] != -999]
    Archivo = Archivo[Archivo["potencia_dbm"] < 0]
    Archivo = Archivo[Archivo["estado_sensor"] == "OK"]
    return Archivo

def Errores(Archivo,Canal):

    ## Sirve para poder filtrar unicamente el canal del usuario y luego sacar el total de errores de ese canal.
    Archivo_Canal_usuario = Archivo[Archivo["canal"] == Canal]


    ## Sirve apra filtrar en todo el archivos todas las mediciones invalidas
    Archivo_Mediciones_Error = Archivo[Archivo["potencia_dbm"] == -999]
    Archivo_Potencia_Invalidas = Archivo[Archivo["potencia_dbm"] >= 0]
    Archivo_Estado_Desactivado = Archivo[Archivo["estado_sensor"] != "OK"]
    

    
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

def Umbral(Archivo,Umbral,Canal):

    ## Se limpia el archivo para poder trabajarlo
    Archivo_filtado = Limpiador(Archivo)


    Archivo_Filtado_Umbral = Archivo_filtado[Archivo_filtado["potencia_dbm"] > Umbral]

    Ocupacion = (
    Archivo_Filtado_Umbral.groupby("canal").size()
    / Archivo_filtado.groupby("canal").size()
    ) * 100

    ## El ocupaciones es un arcihvo tipo CSV.
    #  el primer len son la cantidad de mediciones despues del filtro del canal del usuario.
    #  y el ultimo len es de todas las medicones que pasaron el umbral del usuario

    return Ocupacion,  len(Archivo_filtado[Archivo_filtado["canal"] == Canal]), len(Archivo_Filtado_Umbral[Archivo_Filtado_Umbral["canal"] == Canal])

def Estados(Archivo,Canal,umbral_dbm):
        ## Idea general para un canal

    cantidad_de_mediciones_totales = len(Archivo[Archivo["canal"] == Canal])
    cantidad_de_mediciones_limpias = len(Limpiador(Archivo[Archivo["canal"] == Canal]))


    if (cantidad_de_mediciones_totales > 0):
        ##
        if (((cantidad_de_mediciones_totales - cantidad_de_mediciones_limpias) / cantidad_de_mediciones_totales) > 0.10):
                print("Reportes Faltantes")


    Ocupacion_de_estaciones = Umbral(Archivo, umbral_dbm,Canal)[0]
    Ocupacion_de_estaciones = Ocupacion_de_estaciones.loc[Canal]

    if ((Ocupacion_de_estaciones)>50):
         return "Ocupacion Persistente"
    
    Mediciones_Canal = Archivo[Archivo["canal"] == Canal].copy()

    Mediciones_Canal["hora"] = pd.to_datetime(Mediciones_Canal["timestamp"]).dt.hour

    Cantidad_Mediciones_Dia = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 6) &
        (Mediciones_Canal["hora"] < 18)
    ]

    Cantidad_Mediciones_Noche = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 18) |
        (Mediciones_Canal["hora"] < 6)
    ]


    if (len(Cantidad_Mediciones_Dia) > len(Cantidad_Mediciones_Noche)):
        return "Actividad Horaria"
    else:
        return "actividad Nocturna"

def main():
    x = 2
    umbral_dbm = -85
    Canal = "C04"
    Archivo = pd.read_csv("espectro.csv")
    

    
main()