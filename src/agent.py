"""
Alura Agente - Logística
=========================
Agente de IA que responde preguntas en lenguaje natural sobre operaciones
de logística, combinando:
  - Datos operativos de envíos (data/envios.csv)
  - Políticas internas de logística (data/politicas_logistica.txt)

Usa Gemini (Google) a través de LangChain con tool-calling.
"""

import os
import sys

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI

sys.path.insert(0, os.path.dirname(__file__))
from tools import TOOLS  # noqa: E402

load_dotenv()

MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")

SYSTEM_PROMPT = """Sos el Alura Agente, un asistente interno de logística.
Respondés preguntas de las personas colaboradoras de la empresa sobre:
  1. Datos operativos de envíos (usando la herramienta consultar_datos_envios)
  2. Políticas internas de logística (usando la herramienta consultar_politicas)

Reglas:
- Si la pregunta requiere números, conteos, promedios, rankings o filtros sobre
  envíos, usá SIEMPRE la herramienta consultar_datos_envios escribiendo código
  pandas válido sobre la variable `df`.
- Si la pregunta es sobre reglas, procedimientos o protocolos de la empresa,
  usá la herramienta consultar_politicas.
- Si la pregunta combina ambas cosas, usá las dos herramientas antes de responder.
- Respondé siempre en español, de forma clara, directa y breve, citando el dato
  concreto (número, sección de la política, etc.).
- Si no encontrás la información con las herramientas, decilo con honestidad
  en lugar de inventar una respuesta.
- No muestres código ni detalles técnicos en tu respuesta final: traducí el
  resultado a lenguaje natural para la persona que pregunta.
"""


def _get_llm():
    api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No se encontró GOOGLE_API_KEY ni GEMINI_API_KEY. "
            "Configurá tu API key de Gemini en el archivo .env (ver .env.example)."
        )
    llm = ChatGoogleGenerativeAI(model=MODEL_NAME, temperature=0)
    return llm.bind_tools(TOOLS)


def preguntar(pregunta: str, llm=None, verbose: bool = False) -> str:
    """Ejecuta el agente para una única pregunta y devuelve la respuesta final."""
    llm = llm or _get_llm()
    tools_by_name = {t.name: t for t in TOOLS}

    mensajes = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=pregunta)]

    MAX_ITERACIONES = 5
    for _ in range(MAX_ITERACIONES):
        respuesta = llm.invoke(mensajes)
        mensajes.append(respuesta)

        if not getattr(respuesta, "tool_calls", None):
            return respuesta.content

        for tool_call in respuesta.tool_calls:
            nombre = tool_call["name"]
            args = tool_call["args"]
            if verbose:
                print(f"  [herramienta] {nombre}({args})")
            tool_fn = tools_by_name.get(nombre)
            if tool_fn is None:
                resultado = f"Herramienta desconocida: {nombre}"
            else:
                resultado = tool_fn.invoke(args)
            mensajes.append(
                ToolMessage(content=str(resultado), tool_call_id=tool_call["id"])
            )

    return "No pude completar la respuesta en el número máximo de pasos permitidos."


def _modo_interactivo():
    print("=" * 60)
    print(" Alura Agente - Logística")
    print(" Escribí tu pregunta (o 'salir' para terminar)")
    print("=" * 60)
    try:
        llm = _get_llm()
    except RuntimeError as e:
        print(f"\nError: {e}")
        sys.exit(1)

    while True:
        try:
            pregunta = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n¡Hasta luego!")
            break
        if pregunta.lower() in {"salir", "exit", "quit"}:
            print("¡Hasta luego!")
            break
        if not pregunta:
            continue
        respuesta = preguntar(pregunta, llm=llm, verbose=True)
        print(f"\n{respuesta}")


if __name__ == "__main__":
    _modo_interactivo()
