
import json
from pathlib import Path

from context import cargarDatos
from logic import responder_pregunta
from state import crear_estado
from checklist import (
    crear_checklist,
    guardar_checklist,
    marcar_tarea_completada
)


def solicitar_dia():
    while True:
        try:
            dia = int(input("Introduce el día de onboarding (1-5): "))

            if 1 <= dia <= 5:
                return dia

            print("El día debe estar entre 1 y 5.")

        except ValueError:
            print("Debes introducir un número válido.")


def obtener_ruta_checklist(empleado, dia):
    return (
        Path(__file__).parent.parent
        / "output"
        / f"checklist_{empleado['id']}_dia{dia}.json"
    )


def main():
    datos = cargarDatos()
    estado = crear_estado()

    print("Empleados disponibles:")

    for empleado in datos["empleados"]:
        print(f'{empleado["id"]} - {empleado["nombre"]}')

    id_empleado = input(
        "Introduce tu ID de empleado: "
    ).strip()

    empleado_actual = next(
        (
            empleado
            for empleado in datos["empleados"]
            if empleado["id"] == id_empleado
        ),
        None
    )

    if empleado_actual is None:
        print("ID de empleado no encontrado.")
        return

    dia_onboarding = solicitar_dia()

    estado["dia_onboarding"] = dia_onboarding

    print(f"\nDía de onboarding seleccionado: {dia_onboarding}")

    print("\n¿Qué quieres hacer?")
    print("1. Hacer una pregunta sobre onboarding")
    print("2. Generar mi checklist del día")
    print("3. Marcar una tarea como completada")

    opcion = input(
        "Elige una opción (1, 2 o 3): "
    ).strip()

    ruta_salida = obtener_ruta_checklist(
        empleado_actual,
        dia_onboarding
    )

    if opcion == "2":

        if ruta_salida.exists():
            confirmar = input(
                "Ya existe un checklist para este día. "
                "¿Quieres regenerarlo y perder el progreso? (s/n): "
            ).strip().lower()

            if confirmar != "s":
                print("Se conserva el checklist existente.")
                return

        try:
            print("\nGenerando checklist mediante Gemini...")

            checklist = crear_checklist(
                empleado_actual,
                dia_onboarding,
                datos["documentos"]
            )

            ruta_salida.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            guardar_checklist(checklist, ruta_salida)

            print("\nChecklist generado:")

            print(json.dumps(
                checklist,
                ensure_ascii=False,
                indent=2
            ))

            print(f"\nChecklist guardado en: {ruta_salida}")

        except Exception as error:
            print(f"No se pudo generar el checklist: {error}")

    elif opcion == "1":

        print("\nEscribe 'salir' cuando quieras terminar el chat.")

        while True:
            pregunta = input("\nTú: ").strip()

            if pregunta.lower() == "salir":
                print("Chat terminado.")
                break

            if not pregunta:
                print("Escribe una pregunta para continuar.")
                continue

            respuesta = responder_pregunta(
                pregunta,
                empleado_actual,
                datos,
                estado
            )

            print(f"\nAsistente: {respuesta}")

    elif opcion == "3":

        if not ruta_salida.exists():
            print(
                "Todavía no existe un checklist para este día. "
                "Genera uno primero con la opción 2."
            )
            return

        try:
            with open(
                ruta_salida,
                "r",
                encoding="utf-8"
            ) as archivo:
                checklist = json.load(archivo)

            print(f"\nDía {checklist['dia']}:")

            for numero, tarea in enumerate(
                checklist["tareas"],
                start=1
            ):
                estado_tarea = (
                    "Completada"
                    if tarea["completada"]
                    else "Pendiente"
                )

                print(
                    f"{numero}. [{estado_tarea}] "
                    f"{tarea['titulo']}"
                )

            tarea_numero = int(input(
                "\n¿Qué número de tarea quieres completar? "
            ))

            actualizada = marcar_tarea_completada(
                checklist,
                dia_onboarding,
                tarea_numero
            )

            if actualizada:
                guardar_checklist(checklist, ruta_salida)
                print("¡Tarea marcada como completada y guardada!")
            else:
                print("Número de tarea no válido.")

        except (ValueError, KeyError, OSError) as error:
            print(f"No se pudo actualizar el checklist: {error}")

    else:
        print("Opción no válida. Elige 1, 2 o 3.")


if __name__ == "__main__":
    main()
