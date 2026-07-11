"""
Herramientas (tools) que el agente puede usar para responder preguntas
sobre logística: una para consultar el dataset de envíos (CSV) y otra
para consultar el documento de políticas internas (texto).
"""

import io
import contextlib
import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from langchain_core.tools import tool

# ---------------------------------------------------------------------------
# Carga de datos (se hace una sola vez al importar el módulo)
# ---------------------------------------------------------------------------

DF_ENVIOS = pd.read_csv("data/envios.csv")

with open("data/politicas_logistica.txt", encoding="utf-8") as f:
    _POLITICAS_TEXTO = f.read()

# Partimos el documento de políticas en fragmentos (por sección numerada)
# para poder recuperar solo la parte relevante ante cada pregunta.
_CHUNKS = [c.strip() for c in re.split(r"\n(?=\d\.\d? )", _POLITICAS_TEXTO) if c.strip()]

_VECTORIZER = TfidfVectorizer()
_MATRIZ_CHUNKS = _VECTORIZER.fit_transform(_CHUNKS)


# ---------------------------------------------------------------------------
# Tool 1: consultar datos de envíos (CSV) ejecutando código pandas
# ---------------------------------------------------------------------------

_ALLOWED_NAMES = {"df": DF_ENVIOS, "pd": pd}


@tool
def consultar_datos_envios(codigo_pandas: str) -> str:
    """Ejecuta una expresión o script corto de pandas sobre el DataFrame `df`
    (que contiene los envíos de logística) y devuelve el resultado como texto.

    El DataFrame `df` tiene las columnas:
    id_envio, fecha_envio (YYYY-MM-DD), origen, destino, transportista,
    producto, peso_kg, costo_flete_ars, tiempo_estimado_dias,
    tiempo_real_dias, estado (Entregado/Retrasado/En tránsito/Cancelado/Devuelto),
    calificacion_cliente (1 a 5, solo si el estado es Entregado).

    El código debe usar la variable `df` y, si se trata de un script de varias
    líneas, dejar el resultado final impreso con print(...) o asignado a una
    variable llamada `resultado`.

    Ejemplos de codigo_pandas válido:
    - "df['estado'].value_counts()"
    - "df[df['transportista']=='AndesCargo']['tiempo_real_dias'].mean()"
    - "df.groupby('transportista')['costo_flete_ars'].sum().sort_values(ascending=False)"
    """
    codigo_pandas = codigo_pandas.strip()
    if codigo_pandas.startswith("```"):
        codigo_pandas = codigo_pandas.strip("`")
        codigo_pandas = re.sub(r"^python\n", "", codigo_pandas)

    entorno_local = dict(_ALLOWED_NAMES)
    salida = io.StringIO()

    try:
        with contextlib.redirect_stdout(salida):
            if "\n" in codigo_pandas or "=" in codigo_pandas.split("(")[0]:
                # Script de varias líneas / con asignaciones: exec
                exec(codigo_pandas, {"__builtins__": {}}, entorno_local)
                if "resultado" in entorno_local:
                    print(entorno_local["resultado"])
            else:
                # Expresión simple de una línea: eval y print
                resultado = eval(codigo_pandas, {"__builtins__": {}}, entorno_local)
                print(resultado)
    except Exception as e:
        return f"Error ejecutando el código pandas: {e}. Revisá los nombres de columnas e intentá de nuevo."

    texto = salida.getvalue().strip()
    if not texto:
        return "El código se ejecutó pero no produjo resultado. Usá print(...) o la variable `resultado`."
    # Evitamos respuestas gigantes
    if len(texto) > 3000:
        texto = texto[:3000] + "\n... (resultado truncado)"
    return texto


# ---------------------------------------------------------------------------
# Tool 2: consultar políticas internas de logística (texto)
# ---------------------------------------------------------------------------

@tool
def consultar_politicas(pregunta: str) -> str:
    """Busca en el documento de políticas internas de logística (manejo de
    incidencias, plazos, devoluciones, almacenamiento, costos de flete,
    evaluación de transportistas) los fragmentos más relevantes para
    responder la pregunta dada. Devuelve el texto de las secciones más
    relacionadas para que puedas basar tu respuesta en ellas.
    """
    vector_pregunta = _VECTORIZER.transform([pregunta])
    similitudes = cosine_similarity(vector_pregunta, _MATRIZ_CHUNKS).flatten()
    top_indices = similitudes.argsort()[::-1][:3]

    fragmentos = []
    for i in top_indices:
        if similitudes[i] > 0.05:
            fragmentos.append(_CHUNKS[i])

    if not fragmentos:
        return "No se encontraron secciones del documento de políticas relacionadas con esa pregunta."

    return "\n\n---\n\n".join(fragmentos)


TOOLS = [consultar_datos_envios, consultar_politicas]
