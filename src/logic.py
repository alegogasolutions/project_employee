from context import seleccionar_contexto
from prompts import build_context_block, build_chat_prompt
from gemini_client import llamar_gemini_texto
from validators import validar_pregunta
from state import guardar_turno, obtener_historial


def responder_pregunta(pregunta, empleado, datos, estado):

    # 1. Comprobar si la pregunta es segura.
    es_valida, mensaje = validar_pregunta(pregunta)

    if not es_valida:
        return mensaje

    # 2. Recuperar el día de onboarding.
    dia_onboarding = estado.get("dia_onboarding", 1)

    # 3. Buscar documentos y preguntas frecuentes.
    resultado = seleccionar_contexto(
        pregunta,
        datos,
        departamento=empleado.get("departamento")
    )

    if not resultado["documentos"] and not resultado["faq"]:
        return (
            "No encuentro información suficiente en la documentación "
            "de Bridge SA para responder con seguridad."
        )

    # 4. Preparar el contexto.
    contexto = build_context_block(
        perfil=empleado,
        faq_entries=resultado["faq"],
        documentos=resultado["documentos"]
    )

    # 5. Recuperar el historial.
    historial_texto = obtener_historial(estado)

    # 6. Construir el prompt con el día de onboarding.
    prompt = build_chat_prompt(
        contexto=contexto,
        pregunta=pregunta,
        historial_texto=historial_texto,
        dia_onboarding=dia_onboarding
    )

    # 7. Consultar a Gemini.
    respuesta = llamar_gemini_texto(prompt)

    # 8. Guardar la conversación.
    guardar_turno(estado, pregunta, respuesta)

    return respuesta