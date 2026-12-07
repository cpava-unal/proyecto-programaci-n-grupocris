from archivos import setdatos, historial
import matplotlib.pyplot as plt

'''
las funciones fueron simplificadas desde la ultima entrega ya que solian imprimir en la consola y pedir un input

'''

# Función búsqueda
def buscar(termino, guardar=False):
    x = termino.strip().lower()
    if x == "":
        return "", "Por favor, ingrese un término para buscar."

    cont = 0
    encontrados = []

    for i in range(1, len(setdatos)):
        for y in setdatos[i]:
            if x in y.lower():
                cont += 1
                encontrados.append(setdatos[i])
                break

    if cont == 0:
        return "", f"No se encontró '{termino}' en ningún registro."

    historial(cont, x)

    mensaje_guardado = "No guardado en CSV."
    if guardar:
        with open("resultados_busqueda.csv", "w", encoding="utf-8", newline="") as f:
            f.write(",".join(setdatos[0]) + "\n")
            for fila in encontrados:
                f.write(",".join(fila) + "\n")
        mensaje_guardado = "Guardado en 'resultados_busqueda.csv'."

    def ajustar(texto, ancho):
        texto = texto.strip()
        if len(texto) > ancho:
            return texto[: ancho - 3] + "..."
        return texto

    encabezado = (
        f"{'Rank':<5} | {'Name':<28} | {'Platform':<8} | {'Publisher':<15} | "
        f"{'Developer':<18} | {'Critic':>6} | {'User':>5} | {'Shipped':>7} | {'Year':>4}"
    )
    separador = "-" * len(encabezado)
    lineas = [encabezado, separador]

    for f in encontrados:
        lineas.append(
            f"{ajustar(f[0], 5):<5} | "
            f"{ajustar(f[1], 28):<28} | "
            f"{ajustar(f[2], 8):<8} | "
            f"{ajustar(f[3], 15):<15} | "
            f"{ajustar(f[4], 18):<18} | "
            f"{ajustar(f[5], 6):>6} | "
            f"{ajustar(f[6], 5):>5} | "
            f"{ajustar(f[7], 7):>7} | "
            f"{ajustar(f[8], 4):>4}"
        )

    resumen = f"Resultados encontrados: {cont}   |   Estado CSV: {mensaje_guardado}"
    return "\n".join(lineas), resumen

# Función filtrar (pendiente de migrar a GUI)
def filtrar_por_condicion_numerica(datos, indice_columna, valor_limite):
    registros_filtrados = []
    for fila in datos:
        if len(fila) > indice_columna:
            try:
                valor_actual = float(fila[indice_columna].strip())
                if valor_actual > valor_limite:
                    registros_filtrados.append(fila)
            except ValueError:
                continue
    return registros_filtrados


def filtrar_por_condicion_numerica(datos, indice_columna, valor_limite):
    """
    Filtra los registros de la lista donde el valor de una columna numérica 
    sea estrictamente mayor al valor límite ingresado por el usuario.
    
    """
    #crear una lista vacía para ir guardando solo las filas que cumplan la condición
    registros_filtrados = []
    
    #recorrer la lista principal registro por registro fila por fila mediante un bucle
    for fila in datos:
        
        #verificar que la fila actual tenga la cantidad de columnas suficiente para evitar un error de tipo "IndexError" si hay líneas corruptas
        if len(fila) > indice_columna:
            
            #usar un bloque try-except para manejar posibles errores de conversión
            try:
                #extraer el valor del texto de la columna requerida, eliminar espacios en blanco 
                #en los extremos con .strip() y convertir el valor de texto (str) a decimal (float)
                valor_actual = float(fila[indice_columna].strip())
                
                # evaluar si el número extraído es mayor al umbral definido por el usuario
                if valor_actual > valor_limite:
                    #si se cumple la condición, agregar la fila completa a la lista de resultados
                    registros_filtrados.append(fila)
                    
            except ValueError:
                #si la casilla está vacía o contiene texto no numérico,
                #el programa ignora la fila y continúa con la siguiente sin detenerse
                continue
                
    #retornar la lista final con todos los registros filtrados
    return registros_filtrados

def menu_filtrar_por_condicion(datos):
    '''
    Función que interactúa con el usuario desde la consola, 
    muestra las columnas disponibles, valida los límites y ejecuta el filtro.
    '''
    print("\n FILTRAR POR CONDICIÓN NUMÉRICA ")
    print("Seleccione la columna por la cual desea filtrar:")
    print("1. Ventas Totales en millones (Total_Shipped)")
    print("2. Calificación de la Crítica (Critic_Score)")
    print("3. Calificación de Usuarios (User_Score)")
    print("4. Año de Lanzamiento (Year)")
    
    opcion = input("Ingrese el número de la opción (1-4): ").strip()
    
    # mapeo de opción elegida a su respectivo índice en el CSV y su nombre
    indices_columnas = {
        "1": (7, "Ventas Totales (millones)", 14.64, 82.90),
        "2": (5, "Calificación de Críticos", 5.9, 10.0),
        "3": (6, "Calificación de Usuarios", 3.3, 10.0),
        "4": (8, "Año de Lanzamiento", 1985, 2019)
    }
    
    # validar que la opción elegida sea válida
    if opcion not in indices_columnas:
        print("Opción inválida. Regresando al menú principal...")
        return

    idx_col, nombre_col, min_val, max_val = indices_columnas[opcion]
    
    # informar al usuario el rango válido de datos que existen en el CSV
    print(f"\nHa elegido: {nombre_col}")
    print(f"Los valores en el dataset van desde {min_val} hasta {max_val}.")
    
    # capturar el valor límite validando que sea realmente un número
    try:
        limite = float(input(f"Ingrese el valor límite (debe ingresar un número): "))
    except ValueError:
        print("\nError: Debe ingresar un valor numérico válido (ejemplo: 20.0 o 8.5).")
        return
        
    # llamada a la función de filtrado
    resultados = filtrar_por_condicion_numerica(datos, idx_col, limite)
    
    # mostrar los resultados sin errores
    print(f"\n=== Se encontraron {len(resultados)} registro(s) con {nombre_col} > {limite} ===")
    
    if len(resultados) == 0:
        print("No hay registros en el dataset que superen ese valor.")
    else:
        for reg in resultados:
            # imprimir campos clave: nombre, plataforma y el Valor filtrado
            print(f"- {reg[1]} ({reg[2]}) -> {nombre_col}: {reg[idx_col]}")

def filtrar_interfaz(indice_columna, texto_limite):
    try:
        limite = float(texto_limite.strip())
    except ValueError:
        return "", "Error: Debe ingresar un número válido (ej. 20.0 o 8.5)."

    resultados = filtrar_por_condicion_numerica(setdatos[1:], indice_columna, limite)

    if not resultados:
        return "", f"No se encontraron registros con valor mayor a {limite}."

    def ajustar(texto, ancho):
        texto = texto.strip()
        if len(texto) > ancho:
            return texto[: ancho - 3] + "..."
        return texto

    encabezado = (
        f"{'Rank':<5} | {'Name':<28} | {'Platform':<8} | {'Publisher':<15} | "
        f"{'Developer':<18} | {'Critic':>6} | {'User':>5} | {'Shipped':>7} | {'Year':>4}"
    )
    separador = "-" * len(encabezado)
    lineas = [encabezado, separador]

    for f in resultados:
        lineas.append(
            f"{ajustar(f[0], 5):<5} | "
            f"{ajustar(f[1], 28):<28} | "
            f"{ajustar(f[2], 8):<8} | "
            f"{ajustar(f[3], 15):<15} | "
            f"{ajustar(f[4], 18):<18} | "
            f"{ajustar(f[5], 6):>6} | "
            f"{ajustar(f[6], 5):>5} | "
            f"{ajustar(f[7], 7):>7} | "
            f"{ajustar(f[8], 4):>4}"
        )

    resumen = f"Resultados filtrados: {len(resultados)} registros mayores a {limite}"
    return "\n".join(lineas), resumen
    


# Función top juegos (pendiente de migrar a GUI)
def topgames(cantidad_texto):
    try:
        top = int(cantidad_texto.strip())
        if top <= 0:
            return "Por favor, ingrese un número mayor a 0."
    except ValueError:
        return "Error: Debe ingresar un número entero válido (ejemplo: 10 o 50)."

    limite = min(top, len(setdatos) - 1)

    def ajustar(texto, ancho):
        texto = texto.strip()
        if len(texto) > ancho:
            return texto[: ancho - 3] + "..."
        return texto

    encabezado = (
        f"{'Rank':<5} | {'Name':<28} | {'Platform':<8} | {'Publisher':<15} | "
        f"{'Developer':<18} | {'Critic':>6} | {'User':>5} | {'Shipped':>7} | {'Year':>4}"
    )
    separador = "-" * len(encabezado)
    lineas = [encabezado, separador]

    for f in setdatos[1 : limite + 1]:
        lineas.append(
            f"{ajustar(f[0], 5):<5} | "
            f"{ajustar(f[1], 28):<28} | "
            f"{ajustar(f[2], 8):<8} | "
            f"{ajustar(f[3], 15):<15} | "
            f"{ajustar(f[4], 18):<18} | "
            f"{ajustar(f[5], 6):>6} | "
            f"{ajustar(f[6], 5):>5} | "
            f"{ajustar(f[7], 7):>7} | "
            f"{ajustar(f[8], 4):>4}"
        )

    return "\n".join(lineas)


# Función estadísticas
def estadist():
    categorias = [
        (5, "Puntuación de los Críticos"),
        (6, "Puntuación de los Usuarios"),
        (7, "Total Vendidos (millones)"),
        (8, "Año de Publicación"),
    ]

    bloques = []

    for indice_col, nombre in categorias:
        valores = []
        for i in range(1, len(setdatos)):
            if len(setdatos[i]) > indice_col:
                celda = setdatos[i][indice_col].strip()
                if celda != "":
                    try:
                        valores.append(float(celda))
                    except ValueError:
                        continue

        if len(valores) > 0:
            promedio = sum(valores) / len(valores)
            maximo = max(valores)
            minimo = min(valores)
            bloques.append(
                f"{nombre}\nPromedio: {promedio:.1f}   |   Máximo: {maximo:.1f}   |   Mínimo: {minimo:.1f}"
            )
        else:
            bloques.append(f"{nombre}\nPromedio: N/A   |   Máximo: N/A   |   Mínimo: N/A")

    return "\n\n".join(bloques)

'''
en la funcion de mathplotlib primero calculamos las variables que queremos introducir y luego los ponemos en sus respectivas graficas
'''

def generar_graficos():
    conteo_juegos = {}
    ventas_plat = {}

    for i in range(1, len(setdatos)):
        fila = setdatos[i]
        if len(fila) > 7:
            plataforma = fila[2].strip()
            if plataforma != "":
                conteo_juegos[plataforma] = conteo_juegos.get(plataforma, 0) + 1
                try:
                    ventas = float(fila[7].strip())
                    ventas_plat[plataforma] = ventas_plat.get(plataforma, 0.0) + ventas
                except ValueError:
                    ventas_plat[plataforma] = ventas_plat.get(plataforma, 0.0)

    # Top 5 plataformas con más juegos
    orden_juegos = sorted(conteo_juegos.items(), key=lambda item: item[1], reverse=True)
    top5_juegos = orden_juegos[:5]
    nombres_barras = [p[0] for p in top5_juegos]
    valores_barras = [p[1] for p in top5_juegos]

    # Top 5 plataformas con más ventas + suma del resto
    orden_ventas = sorted(ventas_plat.items(), key=lambda item: item[1], reverse=True)
    top5_ventas = orden_ventas[:5]
    resto_ventas = sum(p[1] for p in orden_ventas[5:])

    etiquetas_pie = [p[0] for p in top5_ventas]
    valores_pie = [p[1] for p in top5_ventas]
    if resto_ventas > 0:
        etiquetas_pie.append("Otros")
        valores_pie.append(resto_ventas)

    # Colores logo PlayStation (rojo, amarillo, verde azulado, azul) + púrpura (+ gris para Otros)
    colores_ps = ["#F3001D", "#F6C300", "#00A69C", "#0068B7", "#7B2CBF"]
    colores_pie = colores_ps[: len(top5_ventas)] + (["#9E9E9E"] if resto_ventas > 0 else [])

    fig, (ax_barras, ax_pie) = plt.subplots(1, 2, figsize=(7.4, 3.8), dpi=100)

    # 1. Gráfico de barras: Top 5 plataformas con más juegos
    barras = ax_barras.bar(nombres_barras, valores_barras, color=colores_ps[: len(nombres_barras)])
    ax_barras.set_title("Top 5 Plataformas por Cantidad de Juegos", fontsize=9.5, fontweight="bold")
    ax_barras.set_xlabel("Plataforma", fontsize=8.5)
    ax_barras.set_ylabel("Cantidad de juegos", fontsize=8.5)
    ax_barras.tick_params(axis="x", labelsize=8)

    if valores_barras:
        ax_barras.set_ylim(0, max(valores_barras) * 1.15)

    for barra in barras:
        altura = barra.get_height()
        ax_barras.text(
            barra.get_x() + barra.get_width() / 2,
            altura,
            f"{int(altura)}",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    # 2. Gráfico de pie: Top 5 plataformas con más ventas + resto
    total_ventas = sum(valores_pie)
    ax_pie.pie(
        valores_pie,
        labels=etiquetas_pie,
        colors=colores_pie,
        autopct=lambda pct: f"{pct:.1f}%\n({pct * total_ventas / 100:.1f}M)" if total_ventas > 0 else "0%",
        startangle=90,
        textprops={"fontsize": 7.5},
    )
    ax_pie.set_title("Top 5 Plataformas por Ventas (vs. Otros)", fontsize=9.5, fontweight="bold")

    fig.tight_layout()
    fig.canvas.draw()
    ancho, alto = fig.canvas.get_width_height()
    datos_rgba = bytes(fig.canvas.buffer_rgba())
    plt.close(fig)

    return datos_rgba, ancho, alto
