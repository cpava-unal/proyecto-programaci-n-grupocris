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
        return "No hay resultados para guardar"
    # preguntar si desea guardar; .strip() quita espacios sobrantes
    resp = input("\n¿Quiere guardar los resultados? (si/no): ").strip()
    # si la respuesta (en minusculas) no es "si", no se guarda nada y se sale
    if resp.lower() != "si":
        return "No se guardaron los resultados"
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
    return f"Resultados guardados exitosamente en: '{nombre}'"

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
        # si el archivo no existe, devolver el aviso para no romper el programa
        return f"No se encontró el archivo '{nombre}'\nAsegúrese de que el nombre sea correcto y que el archivo exista"
    # si hay una fila o menos, solo esta el encabezado (o nada), no hay registros que mostrar
    if len(filas) <= 1:
        return "El archivo está vacío o solo tiene el encabezado"
    # armar el texto: cuantos registros se cargaron (se resta 1 por el encabezado)
    texto = f"-----Se cargaron {len(filas) - 1} registros desde '{nombre}'-----\n"
    # agregar el encabezado (primera fila) separado por " | "
    texto += " | ".join(filas[0])
    # agregar cada registro, saltandose el encabezado
    for fila in filas[1:]:
        texto += "\n" + " | ".join(fila)
    # devolver todo el texto
    return texto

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
    #Validamos que el dataset tenga registros, ademas de la fila de encabezados
    if not datos or len(datos) <= 1:
        print("El dataset está vacío o solo contiene encabezados.")
        return None
    #Exluye la primera fila, para procesaro unicamente los registros.
    filas = datos[1:]
    #uso de conjuntos set par almacenar categorias unicas eliminando duplicados de forma automatica 
    plataformas_unicas = set()
    generos_unicos = set()
    desarrolladores_unicos = set()
    #Listas para acumular los calores numericos validos de cada columna 
    ventas = []
    critic_scores = []
    user_scores = []
    anios = []
    #Recorre cada registro del dataset 
    for fila in filas:
        #verifica que la fila esta completa para evitar un IndexError 
        if len(fila) < 9:
            continue
        #limpiar espacios en blanco y agrega texto a los conjuntos
        if fila[2].strip():
            plataformas_unicas.add(fila[2].strip())
        if fila[3].strip():
            generos_unicos.add(fila[3].strip())
        if fila[4].strip():
            desarrolladores_unicos.add(fila[4].strip())
        #convetir a decimal la calificacion de criticos, ignorando celdas vacias 
        try:
            critic_scores.append(float(fila[5].strip()))
        except ValueError:
            pass
        #convetir a decimal la calificacion de usuarios, ignorando celdas vacias 
        try:
            user_scores.append(float(fila[6].strip()))
        except ValueError:
            pass
        #convertir a decimal las ventas totales en millones.
        try:
            ventas.append(float(fila[7].strip()))
        except ValueError:
            pass
        #convertir a entero el año de lanzamiento.
        try:
            anios.append(int(float(fila[8].strip())))
        except ValueError:
            pass
    #Uso de diccionario para dar estructura jerarquica todas las estadisticas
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
    #Escribir el diccionario en el archivo resumen.json con formato legible. 
    try:
        with open(ruta_salida, "w", encoding="utf-8") as f:
            json.dump(resumen, f, indent=4, ensure_ascii=False)
        print(f"Resumen automático generado en '{ruta_salida}'.")
    except Exception as e:
        print(f"Error al generar '{ruta_salida}': {e}")

    return resumen

# Función para exportar resultados a csv desde la interfaz gráfica (Entrega Final)
def exportar_csv_interfaz(resultados, ruta_archivo):
    """
    Recibe una lista de filas buscadas desde la interfaz gráfica PyQt5
    y la ruta seleccionada por el usuario en el explorador de archivos, para
    generar un archivo CSV limpio sin necesidad de usar input() por consola
    """
    if not resultados:
        return False, "No hay resultados actuales para exportar."

    if not ruta_archivo:
        return False, "Exportación cancelada por el usuario."

    if not ruta_archivo.endswith(".csv"):
        ruta_archivo += ".csv"
    # Bloque try-except para capturar posibles errores de permisos o escritura en disco
    try:
        with open(ruta_archivo, "w", encoding="utf-8", newline="") as f:
            escritor = csv.writer(f)
            escritor.writerow(setdatos[0])  # Escribir encabezado
            escritor.writerows(resultados)  # Escribir registros filtrados/buscados
        return True, f"Resultados exportados exitosamente en:\n{ruta_archivo}"
    except Exception as e:
        return False, f"Error al guardar el archivo CSV: {e}"
