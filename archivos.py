import pandas as pd
from functools import reduce
from datetime import datetime
import csv
import json 

#Abrimos el archivo en un dataframe con pandas
setdatosdf = pd.read_csv("gsales.csv", dtype=str, keep_default_na=False)

#Transferimos la información del dataframe a una lista, para mantener la lógica del programa trabajada hasta el momento. 
setdatos = [setdatosdf.columns.tolist()] + setdatosdf.values.tolist()

#funcion guardado de resultados
def guardar_resultados(resultados):
    # si la lista de resultados esta vacia no hay nada que guardar, se sale de la funcion
    if not resultados:
        print ("No hay resultados para guardar")
        return
    # preguntar si desea guardar; .strip() quita espacios sobrantes
    resp = input("\n¿Quiere guardar los resultados? (si/no): ").strip()
    # si la respuesta (en minusculas) no es "si", no se guarda nada y se sale
    if resp.lower() != "si":
        print ("No se guardaron los resultados")
        return
    # pedir el nombre con el que se guardara el archivo
    nombre = input("Ingrese el nombre con el que lo quiere guardar (ej: mejores.csv): ").strip()
    # si el usuario no escribio la extension, se la agregamos
    if not nombre.endswith(".csv"):
        nombre += ".csv"
    # abrir el archivo en modo escritura ("w"), si ya existe se sobrescribe
    with open(nombre, "w", encoding="utf-8") as f:
        # escribir primero el encabezado (fila 0 del dataset) con las columnas unidas por comas
        f.write(",".join(setdatos[0]) + "\n")
        # escribir cada fila encontrada, una por linea, con sus columnas separadas por comas
        for fila in resultados:
            f.write(",".join(fila) + "\n")
    print(f"Resultados guardados exitosamente en: '{nombre}'")

#Funcion cargar resultados
def cargar_resultados():
    # pedir el nombre del archivo que se quiere cargar
    nombre = input("Ingrese el nombre del archivo que va cargar (ej: mejores.csv): ").strip()
    # agregar la extension .csv si el usuario no la escribio
    if not nombre.endswith(".csv"):
        nombre += ".csv"
    try:
        # abrir el archivo en modo lectura
        with open(nombre, "r", encoding="utf-8") as f:
            # csv.reader separa cada linea en columnas; list() lo convierte en lista de filas
            filas = list(csv.reader(f))
    except FileNotFoundError:
        # si el archivo no existe, avisar y devolver una lista vacia para no romper el programa
        print(f"No se encontró el archivo '{nombre}'\nAsegúrese de que el nombre sea correcto y que el archivo exista")
        return []
    # si hay una fila o menos, solo esta el encabezado (o nada), no hay registros que mostrar
    if len(filas) <= 1:
        print("El archivo está vacío o solo tiene el encabezado")
        return []
    # informar cuantos registros se cargaron (se resta 1 por el encabezado)
    print(f"-----Se cargaron {len(filas) - 1} registros desde '{nombre}'-----")
    # imprimir el encabezado (primera fila) separado por " | "
    print(" | ".join(filas[0]))
    # imprimir cada registro, saltandose el encabezado
    for fila in filas[1:]:
        print(" | ".join(fila))
    # devolver solo los registros (sin el encabezado)
    return filas[1:]

#Historial
def historial(num, cont):

    #Se crea una variable Fecha con los datos en el momento de la consulta
    fecha = datetime.now()
    
    #Se crea un archivo .csv con la información, en el órden deseado
    with open("historial.csv","a+") as f:
        f.seek(0)
        f.write(f"{fecha.strftime("%Y-%m-%d %H:%M")},'{cont}', {num} resultados\n")

#Consulta del historial creado
def consulta_historial():

    #Se abre el archivo historial.csv creado anteriormente.
    with open("historial.csv","r") as f:

        #Se coloca el puntero al principio, para asegurarnos de que en cada ejecución de la función se muestre toda la data.
        f.seek(0)
        
        #Se imprime la información del archivo completo al usuario
        print("\n[--HISTORIAL CONSULTAS--]\n")
        for i in f.readlines():
            print(i.strip())

#Json
def generar_resumen_json(datos, ruta_salida="resumen.json"):
    if not datos or len(datos) <= 1:
        print("El dataset está vacío o solo contiene encabezados.")
        return None

    filas = datos[1:]

    plataformas_unicas = set()
    generos_unicos = set()
    desarrolladores_unicos = set()

    ventas = []
    critic_scores = []
    user_scores = []
    anios = []

    for fila in filas:
        if len(fila) < 9:
            continue

        if fila[2].strip():
            plataformas_unicas.add(fila[2].strip())
        if fila[3].strip():
            generos_unicos.add(fila[3].strip())
        if fila[4].strip():
            desarrolladores_unicos.add(fila[4].strip())

        try:
            critic_scores.append(float(fila[5].strip()))
        except ValueError:
            pass

        try:
            user_scores.append(float(fila[6].strip()))
        except ValueError:
            pass

        try:
            ventas.append(float(fila[7].strip()))
        except ValueError:
            pass

        try:
            anios.append(int(float(fila[8].strip())))
        except ValueError:
            pass

    resumen = {
        "total_registros": len(filas),
        "categorias_unicas": {
            "total_plataformas": len(plataformas_unicas),
            "total_generos": len(generos_unicos),
            "total_desarrolladores": len(desarrolladores_unicos),
            "lista_plataformas": sorted(list(plataformas_unicas)),
            "lista_generos": sorted(list(generos_unicos))
        },
        "ventas_millones": {
            "maximo": max(ventas) if ventas else 0.0,
            "minimo": min(ventas) if ventas else 0.0,
            "promedio": round(sum(ventas) / len(ventas), 2) if ventas else 0.0
        },
        "calificacion_criticos": {
            "maximo": max(critic_scores) if critic_scores else 0.0,
            "minimo": min(critic_scores) if critic_scores else 0.0,
            "promedio": round(sum(critic_scores) / len(critic_scores), 2) if critic_scores else 0.0
        },
        "calificacion_usuarios": {
            "maximo": max(user_scores) if user_scores else 0.0,
            "minimo": min(user_scores) if user_scores else 0.0,
            "promedio": round(sum(user_scores) / len(user_scores), 2) if user_scores else 0.0
        },
        "periodo_anios": {
            "mas_antiguo": min(anios) if anios else 0,
            "mas_reciente": max(anios) if anios else 0
        }
    }

    try:
        with open(ruta_salida, "w", encoding="utf-8") as f:
            json.dump(resumen, f, indent=4, ensure_ascii=False)
        print(f"Resumen automático generado en '{ruta_salida}'.")
    except Exception as e:
        print(f"Error al generar '{ruta_salida}': {e}")

    return resumen
