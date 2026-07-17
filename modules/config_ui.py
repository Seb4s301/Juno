from modules.configuration import establecer_configuracion, ver_configuracion
from modules.voice import hablar


def _mostrar_menu():
    print("\n=== Configuracion de Juno ===")
    print("1. Cambiar voz")
    print("2. Cambiar idioma")
    print("3. Cambiar microfono")
    print("4. Cambiar velocidad")
    print("5. Cambiar saludo")
    print("6. Cambiar despedida")
    print("7. Cambiar humor")
    print("8. Cambiar nombre")
    print("9. Ver configuracion actual")
    print("0. Salir")


def ejecutar_interfaz_configuracion():
    hablar("Abriendo interfaz de configuración.")

    while True:
        _mostrar_menu()
        opcion = input("Selecciona una opcion: ").strip()

        if opcion == "0":
            hablar("Cerrando configuración.")
            return True

        if opcion == "9":
            config = ver_configuracion()
            print(config)
            continue

        mapa = {
            "1": "voz",
            "2": "idioma",
            "3": "microfono",
            "4": "velocidad",
            "5": "saludo",
            "6": "despedida",
            "7": "humor",
            "8": "nombre",
        }

        clave = mapa.get(opcion)
        if not clave:
            print("Opcion invalida.")
            continue

        valor = input(f"Nuevo valor para {clave}: ").strip()
        if not valor:
            print("Debes ingresar un valor.")
            continue

        establecer_configuracion(clave, valor)
