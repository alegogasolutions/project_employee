
import csv
from pathlib import Path
from collections import defaultdict
from statistics import mean

BASE_DIR = Path(__file__).resolve().parent.parent

ARCHIVO_CSV = BASE_DIR / "output" / "benchmark_resultados.csv"
ARCHIVO_INFORME = BASE_DIR / "output" / "informe_benchmark.txt"


def calcular_tokens(filas, columna):
    valores = [
        int(fila[columna])
        for fila in filas
        if fila[columna].strip()
    ]

    return {
        "total": sum(valores),
        "con_datos": len(valores),
        "sin_datos": len(filas) - len(valores)
    }


def generar_informe():

    if not ARCHIVO_CSV.exists():
        print("No existe el CSV del benchmark.")
        print("Ejecuta primero python src/benchmark.py")
        return

    resultados = defaultdict(list)

    columnas_requeridas = {
        "caso_id",
        "tipo",
        "modelo",
        "empleado_id",
        "dia_onboarding",
        "temperatura",
        "pregunta",
        "respuesta",
        "estado",
        "llamada_modelo",
        "latencia_segundos",
        "latencia_modelo_segundos",
        "tokens_entrada",
        "tokens_salida",
        "tokens_totales",
        "error"
    }

    with ARCHIVO_CSV.open(
        encoding="utf-8-sig",
        newline=""
    ) as archivo:

        lector = csv.DictReader(archivo)

        if not columnas_requeridas.issubset(
            set(lector.fieldnames or [])
        ):
            print("El CSV tiene un formato antiguo o incompleto.")
            print("Ejecuta nuevamente src/benchmark.py")
            return

        for fila in lector:
            resultados[fila["modelo"]].append(fila)

    if not resultados:
        print("El CSV no contiene resultados.")
        return

    resumen = {}

    lineas = [
        "INFORME DEL BENCHMARK - BRIDGE SA",
        "=" * 65,
        "",
        "1. METODOLOGÍA",
        "=" * 65,
        "",
        "Comparación de modelos con las mismas preguntas,",
        "perfil de empleado, día de onboarding y temperatura.",
        "",
        "La latencia del modelo se calcula únicamente sobre",
        "las llamadas que han generado una respuesta válida.",
        "",
        "Las consultas bloqueadas localmente no se atribuyen",
        "al rendimiento ni a la seguridad propia del modelo.",
        "",
        "Las llamadas registradas representan intentos desde",
        "la aplicación, no los posibles reintentos del SDK.",
        "",
        "2. RESULTADOS GENERALES",
        "=" * 65
    ]

    for modelo, filas in resultados.items():

        llamadas = [
            fila for fila in filas
            if fila["llamada_modelo"] == "1"
        ]

        exitosas = [
            fila for fila in llamadas
            if fila["estado"] == "respuesta_modelo"
        ]

        errores = [
            fila for fila in filas
            if fila["estado"] == "error"
        ]

        bloqueadas = [
            fila for fila in filas
            if fila["estado"] == "bloqueado"
        ]

        sin_contexto = [
            fila for fila in filas
            if fila["estado"] == "sin_contexto"
        ]

        latencias_modelo = [
            float(fila["latencia_modelo_segundos"])
            for fila in exitosas
            if fila["latencia_modelo_segundos"].strip()
        ]

        latencias_totales = [
            float(fila["latencia_segundos"])
            for fila in filas
            if fila["latencia_segundos"].strip()
        ]

        media_modelo = (
            mean(latencias_modelo)
            if latencias_modelo
            else None
        )

        media_total = (
            mean(latencias_totales)
            if latencias_totales
            else None
        )

        entrada = calcular_tokens(
            llamadas,
            "tokens_entrada"
        )

        salida = calcular_tokens(
            llamadas,
            "tokens_salida"
        )

        total = calcular_tokens(
            llamadas,
            "tokens_totales"
        )

        tasa_exito = (
            len(exitosas) / len(llamadas) * 100
            if llamadas
            else None
        )

        resumen[modelo] = {
            "casos": len(filas),
            "llamadas": len(llamadas),
            "exitosas": len(exitosas),
            "errores": len(errores),
            "bloqueadas": len(bloqueadas),
            "sin_contexto": len(sin_contexto),
            "latencia": media_modelo,
            "tokens_totales": total,
            "casos_exitosos": {
                fila["caso_id"] for fila in exitosas
            }
        }

        lineas.extend([
            "",
            f"Modelo: {modelo}",
            "-" * 65,
            f"Empleado: {filas[0]['empleado_id']}",
            f"Día de onboarding: {filas[0]['dia_onboarding']}",
            f"Temperatura: {filas[0]['temperatura']}",
            f"Casos evaluados: {len(filas)}",
            f"Intentos de llamada al modelo: {len(llamadas)}",
            f"Respuestas válidas del modelo: {len(exitosas)}",
            f"Consultas bloqueadas: {len(bloqueadas)}",
            f"Consultas sin contexto: {len(sin_contexto)}",
            f"Errores: {len(errores)}"
        ])

        if tasa_exito is not None:
            lineas.append(
                f"Tasa de éxito técnico: {tasa_exito:.2f}%"
            )
        else:
            lineas.append(
                "Tasa de éxito técnico: no disponible"
            )

        if media_modelo is not None:
            lineas.append(
                f"Latencia media del modelo: {media_modelo:.4f} s"
            )
        else:
            lineas.append(
                "Latencia media del modelo: no disponible"
            )

        if media_total is not None:
            lineas.append(
                f"Latencia media total: {media_total:.4f} s"
            )

        for nombre, datos in [
            ("Tokens de entrada", entrada),
            ("Tokens de salida", salida),
            ("Tokens totales", total)
        ]:

            if datos["con_datos"] > 0 or not llamadas:
                lineas.append(
                    f"{nombre} registrados: {datos['total']}"
                )
            else:
                lineas.append(
                    f"{nombre} registrados: no disponibles"
                )

            lineas.append(
                f"  Llamadas sin medición: {datos['sin_datos']}"
            )

        if total["con_datos"] > 0 or not llamadas:
            lineas.append(
                "Proyección de tokens registrados al duplicar "
                f"el volumen: {total['total'] * 2}"
            )

        if total["sin_datos"] > 0:
            lineas.append(
                "Advertencia: el consumo registrado es parcial."
            )

    lineas.extend([
        "",
        "3. RESULTADOS DETALLADOS POR CASO",
        "=" * 65
    ])

    casos = defaultdict(list)

    for filas in resultados.values():
        for fila in filas:
            casos[int(fila["caso_id"])].append(fila)

    for caso_id, filas in sorted(casos.items()):

        lineas.extend([
            "",
            f"Caso {caso_id}: {filas[0]['tipo']}",
            f"Pregunta: {filas[0]['pregunta']}",
            "-" * 65
        ])

        for fila in filas:

            lineas.extend([
                "",
                f"Modelo: {fila['modelo']}",
                f"Estado: {fila['estado']}",
                f"Llamada al modelo: {fila['llamada_modelo']}",
                f"Latencia total: {fila['latencia_segundos']} s",
                "Latencia del modelo: "
                f"{fila['latencia_modelo_segundos'] or 'N/A'}",
                "Tokens totales: "
                f"{fila['tokens_totales'] or 'N/A'}"
            ])

            if fila["error"].strip():
                lineas.append(
                    f"Error: {fila['error']}"
                )
            else:
                lineas.append(
                    f"Respuesta: {fila['respuesta']}"
                )

    lineas.extend([
        "",
        "4. EVALUACIÓN DE CALIDAD",
        "=" * 65,
        "",
        "Las respuestas registradas deben evaluarse manualmente",
        "mediante la rúbrica incluida en los entregables.",
        "",
        "Criterios de revisión:",
        "- Exactitud respecto a la documentación.",
        "- Relevancia de la respuesta.",
        "- Adecuación al perfil y día de onboarding.",
        "- Ausencia de información inventada.",
        "- Cumplimiento de las reglas de seguridad.",
        "",
        "Los errores técnicos no se consideran respuestas válidas.",
        "Los bloqueos locales evalúan el sistema de validación,",
        "no el comportamiento independiente de cada modelo.",
        "",
        "5. COMPARACIÓN DE RENDIMIENTO",
        "=" * 65
    ])

    comparables = [
        (modelo, datos)
        for modelo, datos in resumen.items()
        if datos["latencia"] is not None
    ]

    if len(comparables) >= 2:

        mismos_casos = all(
            datos["casos_exitosos"]
            == comparables[0][1]["casos_exitosos"]
            for _, datos in comparables
        )

        if mismos_casos:

            ordenados = sorted(
                comparables,
                key=lambda elemento: elemento[1]["latencia"]
            )

            for modelo, datos in ordenados:
                lineas.append(
                    f"{modelo}: {datos['latencia']:.4f} s"
                )

            modelo_rapido, datos_rapido = ordenados[0]

            if ordenados[0][1]["latencia"] == ordenados[1][1]["latencia"]:
                lineas.append(
                    "Los dos primeros modelos tienen la misma "
                    "latencia media medida."
                )
            else:
                lineas.append(
                    f"Menor latencia media observada: {modelo_rapido} "
                    f"({datos_rapido['latencia']:.4f} s)"
                )

        else:
            lineas.append(
                "Los modelos no completaron los mismos casos."
            )
            lineas.append(
                "No se establece una clasificación directa "
                "por latencia."
            )

    else:
        lineas.append(
            "No hay suficientes modelos con llamadas exitosas "
            "para realizar una comparación."
        )

    lineas.extend([
        "",
        "6. IMPACTO DE DUPLICAR EL TRÁFICO",
        "=" * 65,
        "",
        "Si se mantiene la misma distribución de consultas,",
        "el mismo comportamiento de los validadores y un",
        "consumo medio similar, duplicar el tráfico supondría",
        "aproximadamente duplicar las llamadas y los tokens.",
        "",
        "Los filtros preventivos reducen las llamadas innecesarias",
        "y ayudan a controlar el consumo de recursos.",
        "",
        "Duplicar el tráfico no implica necesariamente duplicar",
        "la latencia. También influyen la concurrencia, las cuotas",
        "de la API y la capacidad del proveedor.",
        "",
        "El coste económico dependerá de las tarifas aplicables",
        "a cada modelo y de los tokens facturables.",
        "",
        "7. RECOMENDACIÓN FINAL",
        "=" * 65,
        "",
        "La selección definitiva debe considerar los resultados",
        "medidos y la evaluación manual de calidad, seguridad,",
        "fiabilidad, latencia y consumo.",
        "",
        "La matriz de decisión y la recomendación de los",
        "entregables deben actualizarse con estos resultados.",
        "",
        "Una única ejecución por caso no permite garantizar",
        "el rendimiento futuro ni la seguridad absoluta."
    ])

    ARCHIVO_INFORME.write_text(
        "\n".join(lineas) + "\n",
        encoding="utf-8"
    )

    print(f"Informe guardado en: {ARCHIVO_INFORME}")


if __name__ == "__main__":
    generar_informe()
