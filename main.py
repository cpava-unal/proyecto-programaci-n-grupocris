from archivos import setdatos, generar_resumen_json, cargar_resultados, consulta_historial
from analisis import buscar, menu_filtrar_por_condicion, topgames, estadist

#menu principal

print("\nProyecto de Programación GSales\n" 
        "Primera Entrega\n"
        "\n Integrantes:"
        "\n   Edwin Andres Niño Garcia"
        "\n   Henry Andres Fernandez Lozano"
        "\n   Emmanuel Diaz Montes"
        "\n   Camilo Alejandro Arevalo Inampues"
        "\n   Cristhian Sosyaer Pava Mendoza"
        "\n DataSet Escogido: Video Game Sales Data\n"
        " link: https://www.kaggle.com/datasets/holmjason2/videogamedata"
        )
generar_resumen_json(setdatos)

#Menu principal
"""
El menu donde se ejecutan las funciones
las funciones de Buscar() y estadist() no tienen parametros ya que esas llevan a sus propios submenus donde se piden los valores a consultar
la funcion topgames() pide el parametro ya que es una funcion sencilla
La funcion menu_filtrar_por_condicion() pide como parametro la lista del dataset
"""
menu = str()
while menu != 0:
    menu = input("\n[-----MENU PRINCIPAL-----]\n"
                "1. Busqueda Por Terminos\n"
                "2. Filtrar Por condicion\n"
                "3. Consular Top Juegos Vendidos\n"
                "4. Estadisticas\n"
                "5. Historial\n"
                "6. Cargar los reultados\n"
                "7. Salir\n"
                "Ingrese Una Opcion: ")
    
    if menu == "1":
        buscar()
    elif menu == "2":
        menu_filtrar_por_condicion(setdatos)
    elif menu == "3":
        topconsultado = int(input("Ingrese el top de juegos que desea Consultar: "))
        topgames(topconsultado)
    elif menu == "4":
        print(estadist())
    elif menu == "5":
        consulta_historial()
    elif menu == "6":
        cargar_resultados()
    elif menu == "7":
        print("Cerrando Programa... Gracias por Consultar!")
        break
    else:
        print("Opcion Invalida, Intentelo denuevo. ")
