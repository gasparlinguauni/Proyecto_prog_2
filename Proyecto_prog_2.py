import math
import numpy
import matplotlib
import scipy
import pandas
import pandas as pd
import numpy as np

def Limpiador (Archivo):

    ## Filtra el archivo para solo tomar mediciones validas y lo retorna
    Archivo = Archivo[Archivo["potencia_dbm"] != -999]
    Archivo = Archivo[Archivo["potencia_dbm"] < 0]
    Archivo = Archivo[Archivo["estado_sensor"] == "OK"]
    return Archivo


def Mediciones (Archivo,Canal):

    ## Filtra el archivo por el canal del usuario y luego devuelve una lista con todas esas mediciones
    Mediciones_Grafica = Archivo[Archivo["canal"] == Canal]["potencia_dbm"].tolist()
    return Mediciones_Grafica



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



def Promedio (Archivo, Canal,Cantidad):

    ## A la funcion el entra un archivo tipo CSV un stirng y un int
    ## Esta linea trnasforma nuestra columpa de tiempo en un formato que pandas lo sabe leer
    Archivo["timestamp"] = pd.to_datetime(Archivo["timestamp"])

    ## En este bloque lo que se hace es hacignarle a la bariable el valor del archivo CSV filtrado por el canal del usuario.
    # Luego se filtra por horas para los pormedios que se hacen con 1 hora de difernecia entre promedios.
    # Luego tambien se transforman la potencia que esta en dBm a wats.
    
    Mediciones_estacion = Archivo[Archivo["canal"] == Canal].copy()
    Mediciones_estacion["hora"] = Mediciones_estacion["timestamp"].dt.floor("h")
    Mediciones_estacion["potencia_w"] = 10 ** ((Mediciones_estacion["potencia_dbm"] - 30) / 10) 

    ## Se calcula el promedio por hora segun la cantidad de mediciones dichas por el usuario.
    Promedio = (
        Mediciones_estacion
        .groupby("hora")
        .head(Cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
        )
    
    # Se lleva devuelta a dBm 
    Mediciones_estacion["potencia_w"] = 10 * np.log10(Mediciones_estacion["potencia_w"]) + 30

    ##  Y retorna una lista con todas las mediciones en orden cronologico
    return Promedio.tolist()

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

def Estados(Archivo,Canal,umbral_dbm):
        
    ## Le entra el archivo y los parametros del usuario para poder utilzar otras funciones del codigo y esta.
    # Filtra para detreminar el parametro de 1 canal
    cantidad_de_mediciones_totales = len(Archivo[Archivo["canal"] == Canal])
    cantidad_de_mediciones_limpias = len(Limpiador(Archivo[Archivo["canal"] == Canal]))

    
    if (cantidad_de_mediciones_totales > 0):
        ## Con saca el porsentaje de las mediciones faltantes y se superan el 10% retorna Reportes Faltantes
        if (((cantidad_de_mediciones_totales - cantidad_de_mediciones_limpias) / cantidad_de_mediciones_totales) > 0.10):
                return("Reportes Faltantes")

    ## Usa el primer retorno de Umbral y lo filtra con el canal 
    Ocupacion_de_estaciones = Umbral(Archivo, umbral_dbm,Canal)[0]
    Ocupacion_de_estaciones = Ocupacion_de_estaciones.loc[Canal]
    ## Compara si el prosentaje de ocupacion es mallor al 50% y si lo es retorna Ocupacion Persistente
    if ((Ocupacion_de_estaciones)>50):
         return "Ocupacion Persistente"

    ## Crea una copia del archivo con el filtro por canal y luego trnasforma la columna hora en timestamp de pandas
    Mediciones_Canal = Archivo[Archivo["canal"] == Canal].copy()
    Mediciones_Canal["hora"] = pd.to_datetime(Mediciones_Canal["timestamp"]).dt.hour

    ## Agrupa las mediciones que estan entre las horas 6 y 18
    Cantidad_Mediciones_Dia = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 6) &
        (Mediciones_Canal["hora"] < 18)
    ]
    ## Agrupa las mediciones que estan entre las horas 18 y 6
    Cantidad_Mediciones_Noche = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 18) |
        (Mediciones_Canal["hora"] < 6)
    ]

    ##comapra si la cantidad de mediciones de dia son mas que las de noche.
    # Y retorna su horario de mallor uso.
    if (len(Cantidad_Mediciones_Dia) > len(Cantidad_Mediciones_Noche)):
        return "Actividad Horaria"
    else:
        return "actividad Nocturna"


def Estados_Todos(Archivo, Umbral_Usuario):

    ## Le entra el archivco y el Umbral del usuario
    #crea una lista para guardar los estados
    Lista_Estados = []

    ## Filtra el archivo por canal
    Canales = Archivo["canal"].unique()

    ##agrupa los estados de todos los canales y lo retorna
    for Canal in Canales:
        Estado_Canal = Estados(Archivo, Canal, Umbral_Usuario)
        Lista_Estados.append(Estado_Canal)

    return Lista_Estados

def main():

    ##Aca van los datos que escoje el usuario
    #Integrak estas baruables con la interfas grafica !!!!
    Archivo = pd.read_csv("espectro.csv")
    Canal_Usuario =  "C04"
    Ventana_Usuario = 5
    Umbral_Usuario = -85

    ## Aca se sacan los valores del canal que se busca graficar
    Mediciones_Graficas = Mediciones(Archivo,Canal_Usuario)
    #print("")
    #print ("Mediciones grafica",Mediciones_Graficas)

    ## aca se saca guarda como lista el promedio de las mediciones con los datos del usuario
    Promedio_Grafica = Promedio(Archivo,Canal_Usuario,Ventana_Usuario)
    ## Para Probar
    #print("")
    #print("Promedio Grafica",Promedio_Grafica)

    Ocupacion_por_canal, Mediciones_totales, Mediciones_Umbral = Umbral(Archivo,Umbral_Usuario,Canal_Usuario)
    ## Para Probar
    #print("")
    #print("Ocupacion por canal",Ocupacion_por_canal) 
    #print("Mediciones totales",Mediciones_totales) 
    #print("Mediciones_Umbral",Mediciones_Umbral)
    
    Archivo_Mediciones_Error, Archivo_Potencia_Invalidas, Archivo_Estado_Desactivado, Total_Errores_Usuario = Errores(Archivo,Canal_Usuario)

    ## Para probar
    #print("")
    #print("Total_Errores_Usuario",Total_Errores_Usuario)
    #print("Archivo_Mediciones_Error",Archivo_Mediciones_Error)
    #print("Archivo_Potencia_Invalidas",Archivo_Potencia_Invalidas)
    #print("Archivo_Estado_Desactivado",Archivo_Estado_Desactivado)

    ## Lista el estado de todos los canales para el cuadro
    Lista = Estados_Todos(Archivo, Umbral_Usuario)
    


main()