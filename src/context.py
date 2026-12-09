import json
import re
import unicodedata
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def cargar_json(ruta: Path):
    with ruta.open(encoding="utf-8") as f:
        return json.load(f)


def cargarDatos():
    return {
        "empresa": cargar_json(DATA_DIR / "empresa.json"),
        "documentos": cargar_json(DATA_DIR / "onboarding_docs.json"),
        "faq": cargar_json(DATA_DIR / "faq_onboarding.json"),
        "empleados": cargar_json(DATA_DIR / "empleados_demo.json")
    }


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())

    return "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )


def tokenizar(texto):
    palabras = re.findall(r"[a-z0-9]+", normalizar(texto))

    sinonimos = {
        "herramientas": "herramienta",
        "tools": "herramienta",
        "preparar": "setup",
        "preparo": "setup",
        "empezar": "inicio",
        "trabajar": "trabajo",
        "tareas": "tarea",
        "actividades": "actividad",
        "dias": "dia",
        "accesos": "acceso",
        "permisos": "permiso",
        "bajas": "baja"
    }

    palabras_vacias = {
        "a", "al", "de", "del", "el", "en", "la", "las",
        "los", "un", "una", "y", "o", "que", "como",
        "para", "por", "con", "me", "mi", "tengo", "debo",
        "puedo", "hoy", "necesito", "saber", "seguir",
        "indicas", "indicar", "pasos", "hacer", "hago",
        "se", "es", "si", "no", "tu", "su", "sus",
        "ha", "he", "han", "este", "esta", "sobre",
        "cual", "cuales", "durante", "puedes", "quiero"
    }

    resultado = set()

    for palabra in palabras:
        palabra = sinonimos.get(palabra, palabra)

        if palabra not in palabras_vacias and len(palabra) > 1:
            resultado.add(palabra)

    return resultado


def puntuar(texto, palabras_pregunta):
    palabras_documento = tokenizar(texto)
    return len(palabras_pregunta & palabras_documento)


def seleccionar_contexto(
    pregunta,
    datos,
    departamento=None,
    max_docs=3,
    max_faq=2
):
    palabras_pregunta = tokenizar(pregunta)
    departamento = (departamento or "").lower()

    herramientas_por_departamento = {
        "sales": {"hubspot"},
        "engineering": {"github", "jira", "notion"},
        "operations": set(),
        "people": set()
    }

    consulta_herramientas = "herramienta" in palabras_pregunta
    herramientas_especificas = set()

    if consulta_herramientas:

        # Evitar que términos genéricos desplacen
        # documentos relacionados con herramientas.
        palabras_pregunta.difference_update({
            "trabajo",
            "inicio"
        })

        herramientas_especificas = (
            herramientas_por_departamento.get(
                departamento, set()
            )
        )

        palabras_pregunta.update({
            "slack",
            "google",
            "workspace",
            "correo",
            "email",
            "notion"
        })

        palabras_pregunta.update(herramientas_especificas)

    # 1. Seleccionar las FAQ relevantes.
    faq_puntuadas = []

    for faq in datos["faq"]:
        texto_principal = " ".join([
            faq.get("pregunta", ""),
            " ".join(faq.get("tags", []))
        ])

        puntuacion = (
            3 * puntuar(texto_principal, palabras_pregunta)
            + puntuar(
                faq.get("respuesta_corta", ""),
                palabras_pregunta
            )
        )

        if puntuacion > 0:
            faq_puntuadas.append((puntuacion, faq))

    faq_puntuadas.sort(
        key=lambda elemento: elemento[0],
        reverse=True
    )

    faq_seleccionadas = [
        faq for _, faq in faq_puntuadas[:max_faq]
    ]

    # 2. Identificar las fuentes originales de las FAQ.
    ids_documentos_faq = {
        faq.get("doc_id")
        for faq in faq_seleccionadas
        if faq.get("doc_id")
    }

    # 3. Puntuar los documentos según su relevancia.
    documentos_puntuados = []

    for doc in datos["documentos"]:
        texto_principal = " ".join([
            doc.get("titulo", ""),
            " ".join(doc.get("tags", []))
        ])

        cuerpo = doc.get("cuerpo", "")

        relevancia = (
            3 * puntuar(texto_principal, palabras_pregunta)
            + puntuar(cuerpo, palabras_pregunta)
        )

        vinculado_faq = doc.get("id") in ids_documentos_faq

        # No seleccionar documentos irrelevantes.
        if relevancia == 0 and not vinculado_faq:
            continue

        afinidad_departamento = bool(departamento) and (
            doc.get("departamento", "").lower() == departamento
            or departamento in doc.get("tags", [])
        )

        puntuacion = relevancia

        # Bonificación moderada para las fuentes de FAQ.
        if vinculado_faq:
            puntuacion += 3

        # Favorecer documentos relevantes del departamento.
        if afinidad_departamento and relevancia > 0:
            puntuacion += 3

        # Reforzar las herramientas propias del departamento.
        if consulta_herramientas and afinidad_departamento:
            coincidencias = puntuar(
                texto_principal + " " + cuerpo,
                herramientas_especificas
            )

            puntuacion += 4 * coincidencias

        documentos_puntuados.append((
            puntuacion,
            vinculado_faq,
            afinidad_departamento,
            doc
        ))

    # 4. Ordenar por puntuación total.
    documentos_puntuados.sort(
        key=lambda elemento: (
            elemento[0],
            elemento[1],
            elemento[2]
        ),
        reverse=True
    )

    documentos_seleccionados = [
        doc
        for _, _, _, doc in documentos_puntuados[:max_docs]
    ]

    return {
        "documentos": documentos_seleccionados,
        "faq": faq_seleccionadas
    }