"""
Interfaz web mínima para el Alura Agente - Logística.
Ejecutar con: streamlit run app.py --server.port 8501 --server.address 0.0.0.0
"""

import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from agent import preguntar, _get_llm  # noqa: E402

st.set_page_config(page_title="Alura Agente - Logística", page_icon="🚚")
st.title("🚚 Alura Agente - Logística")
st.caption(
    "Preguntá sobre envíos (datos operativos) o políticas internas de logística."
)

with st.expander("Ejemplos de preguntas"):
    st.markdown(
        """
        - ¿Cuál fue el transportista con más entregas retrasadas?
        - ¿Cuál es el tiempo promedio de entrega desde Buenos Aires?
        - ¿Qué hacer si un cliente reporta un producto dañado?
        - ¿Cuánto costó en total el flete de envíos de Insumos médicos?
        - ¿Cuándo se considera que un envío está extraviado?
        """
    )

if "GOOGLE_API_KEY" not in os.environ and "GEMINI_API_KEY" not in os.environ:
    st.error(
        "Falta configurar la API key de Gemini. Creá un archivo `.env` "
        "basado en `.env.example` con tu GOOGLE_API_KEY."
    )
    st.stop()

if "llm" not in st.session_state:
    st.session_state.llm = _get_llm()
if "historial" not in st.session_state:
    st.session_state.historial = []

for rol, contenido in st.session_state.historial:
    with st.chat_message(rol):
        st.markdown(contenido)

pregunta = st.chat_input("Escribí tu pregunta sobre logística...")
if pregunta:
    st.session_state.historial.append(("user", pregunta))
    with st.chat_message("user"):
        st.markdown(pregunta)

    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            respuesta = preguntar(pregunta, llm=st.session_state.llm)
            st.markdown(respuesta)
    st.session_state.historial.append(("assistant", respuesta))
