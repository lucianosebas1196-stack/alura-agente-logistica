# 🚚 Alura Agente - Logística

Agente de inteligencia artificial que responde en lenguaje natural preguntas
sobre las operaciones de logística de una empresa: estado y costos de envíos,
desempeño de transportistas, y políticas internas de manejo de incidencias,
devoluciones y almacenamiento — sin que nadie tenga que abrir una planilla o
un manual.

Proyecto final del curso **Alura Agente**.

## 📋 El problema

El equipo de logística maneja dos tipos de información dispersa:

- **Datos operativos** de envíos (CSV): fechas, transportistas, costos, estados, tiempos.
- **Políticas internas** (documento de texto): protocolos ante daños, retrasos,
  extravíos, devoluciones, almacenamiento y evaluación de transportistas.

Este agente permite consultar ambas fuentes con una sola pregunta en español,
sin necesidad de abrir ningún archivo.

## 🏗️ Arquitectura

```
┌─────────────┐      ┌──────────────────────────┐      ┌────────────────────┐
│   Usuario   │─────▶│   Agente (Gemini + LC)   │─────▶│  Respuesta en       │
│  (pregunta) │      │  src/agent.py            │      │  lenguaje natural   │
└─────────────┘      └──────────┬───────────────┘      └────────────────────┘
                                 │ decide qué herramienta usar
                 ┌───────────────┴────────────────┐
                 ▼                                 ▼
   ┌─────────────────────────┐      ┌───────────────────────────────┐
   │ consultar_datos_envios  │      │ consultar_politicas            │
   │ (src/tools.py)          │      │ (src/tools.py)                 │
   │ Ejecuta código pandas   │      │ Búsqueda por similitud TF-IDF  │
   │ sobre data/envios.csv   │      │ sobre políticas_logistica.txt  │
   └─────────────────────────┘      └───────────────────────────────┘
```

**Flujo:** el modelo Gemini recibe la pregunta con tool-calling habilitado.
Decide si necesita datos cuantitativos (usa `consultar_datos_envios`, que
ejecuta pandas sobre el dataset de envíos), información de políticas (usa
`consultar_politicas`, que recupera los fragmentos más relevantes del
documento por similitud de texto), ambas, o ninguna. Con los resultados de
las herramientas, redacta la respuesta final en español.

**¿Por qué este enfoque en vez de un RAG con vector store pesado?**
Para el documento de políticas (texto corto y estructurado en secciones),
una búsqueda TF-IDF es liviana, rápida, no requiere llamadas a una API de
embeddings y es perfectamente suficiente. Para los datos de envíos, dejar
que el modelo escriba su propia consulta pandas es más flexible y preciso
que un RAG, porque las preguntas suelen requerir agregaciones (promedios,
sumas, conteos) que un buscador semántico no resuelve bien.

## 📁 Estructura del repositorio

```
alura-agente-logistica/
├── app.py                      # Interfaz web (Streamlit)
├── requirements.txt
├── Dockerfile
├── .env.example
├── data/
│   ├── envios.csv              # Dataset sintético de 1500 envíos
│   └── politicas_logistica.txt # Políticas internas de logística
├── src/
│   ├── agent.py                # Orquestación del agente (Gemini + tool loop)
│   └── tools.py                # Herramientas: consulta de datos y de políticas
├── deploy/
│   └── oci_setup.sh            # Script de deploy en OCI Compute (Docker)
└── tests/
    └── test_tools_offline.py   # Prueba las herramientas sin necesidad de API key
```

## ⚙️ Tecnologías usadas

| Función | Tecnología |
|---|---|
| Lenguaje | Python 3.11 |
| Orquestación del agente | LangChain (`langchain-core`) |
| Modelo de lenguaje | Gemini (`langchain-google-genai`) |
| Lectura de datos | Pandas |
| Búsqueda en políticas | scikit-learn (TF-IDF + similitud coseno) |
| Interfaz | Streamlit |
| Deploy | Docker sobre OCI Compute |

## 🚀 Cómo ejecutar en local

### 1. Cloná el repo e instalá dependencias

```bash
git clone <URL_DE_TU_REPO>
cd alura-agente-logistica
python -m venv venv
source venv/bin/activate   # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configurá tu API key de Gemini

Conseguila gratis en [Google AI Studio](https://aistudio.google.com/apikey).

```bash
cp .env.example .env
# Editá .env y pegá tu key en GOOGLE_API_KEY=...
```

### 3. Generá el dataset (ya viene incluido, pero podés regenerarlo)

```bash
python data/generar_dataset.py
```

### 4. Probá el agente por consola

```bash
python src/agent.py
```

```
> ¿Cuál fue el transportista con más entregas retrasadas?
> ¿Qué hacer si un cliente reporta un producto dañado?
> salir
```

### 5. (Opcional) Corré la interfaz web

```bash
streamlit run app.py
```

Abrí `http://localhost:8501` en el navegador.

## 💬 Ejemplos de preguntas y respuestas

| Pregunta | Fuente que consulta el agente |
|---|---|
| "¿Cuál fue el transportista con más entregas retrasadas?" | Datos de envíos (CSV) |
| "¿Cuál es el costo total de flete de envíos de Insumos médicos?" | Datos de envíos (CSV) |
| "¿Cuál es el tiempo promedio de entrega desde Buenos Aires?" | Datos de envíos (CSV) |
| "¿Qué hacer si un cliente reporta un producto dañado?" | Políticas internas |
| "¿Cuándo se considera que un envío está extraviado?" | Políticas internas |
| "El transportista RutaSur tuvo muchos retrasos este mes, ¿qué dice la política y cuántos retrasos tuvo realmente?" | Ambas fuentes |

## ☁️ Deploy en OCI Compute

1. Creá una instancia Compute en OCI (Ubuntu 22.04 o 24.04, forma `VM.Standard.E2.1.Micro` alcanza para el free tier).
2. Abrí el puerto **8501** en la Security List / Network Security Group de la subred.
3. Conectate por SSH y cloná el repositorio:
   ```bash
   git clone <URL_DE_TU_REPO>
   cd alura-agente-logistica
   cp .env.example .env   # y completá tu GOOGLE_API_KEY
   ```
4. Corré el script de instalación (instala Docker, construye la imagen y levanta el contenedor):
   ```bash
   bash deploy/oci_setup.sh
   ```
5. Accedé desde tu navegador a `http://<IP_PUBLICA_DE_LA_INSTANCIA>:8501`.

> 📸 **Acá va el link o captura de pantalla de la aplicación corriendo en OCI**
> (agregar después de hacer el deploy real, como pide la consigna).

## 🧪 Verificar que las herramientas funcionan sin gastar cuota de API

```bash
python tests/test_tools_offline.py
```

Este script ejecuta las herramientas de consulta directamente (sin pasar por
el modelo de lenguaje), útil para validar rápido que el dataset y el
documento de políticas se leen y consultan correctamente.

## 📝 Notas de diseño

- El dataset (`data/envios.csv`) es sintético, generado con `data/generar_dataset.py`,
  pensado para simular 1500 envíos reales de una empresa argentina con 15
  ciudades, 6 transportistas y 5 estados posibles. Podés reemplazarlo por tus
  propios datos manteniendo las mismas columnas, o generar uno nuevo.
- El agente prioriza siempre responder en lenguaje natural y no exponer código
  ni tecnicismos en la respuesta final.
- Se limitó intencionalmente el diseño de la interfaz (Streamlit por defecto,
  sin estilos personalizados) para enfocar el esfuerzo en que el agente
  funcione bien, como recomienda la consigna del challenge.
