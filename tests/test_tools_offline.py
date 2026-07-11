"""
Prueba las herramientas del agente sin necesidad de API key ni de llamar
al modelo de lenguaje. Útil para validar rápido que el dataset y el
documento de políticas se leen y consultan correctamente.

Correr desde la raíz del proyecto: python tests/test_tools_offline.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
os.chdir(os.path.join(os.path.dirname(__file__), ".."))  # data/ es relativo a la raíz

from tools import consultar_datos_envios, consultar_politicas  # noqa: E402


def test_consultar_datos_envios():
    resultado = consultar_datos_envios.invoke({"codigo_pandas": "df['estado'].value_counts()"})
    assert "Entregado" in resultado
    print("✅ consultar_datos_envios: conteo por estado OK")

    resultado = consultar_datos_envios.invoke({
        "codigo_pandas": "df.groupby('transportista')['tiempo_real_dias'].mean().sort_values(ascending=False)"
    })
    assert "transportista" in resultado
    print("✅ consultar_datos_envios: agrupación por transportista OK")

    resultado = consultar_datos_envios.invoke({"codigo_pandas": "columna_inexistente_xyz"})
    assert "Error" in resultado
    print("✅ consultar_datos_envios: manejo de errores OK")


def test_consultar_politicas():
    resultado = consultar_politicas.invoke({"pregunta": "que hacer si un producto llega dañado"})
    assert "reposición" in resultado.lower() or "reembolso" in resultado.lower()
    print("✅ consultar_politicas: producto dañado OK")

    resultado = consultar_politicas.invoke({"pregunta": "cuando se considera un envio extraviado"})
    assert "10 días" in resultado or "extraviado" in resultado.lower()
    print("✅ consultar_politicas: envío extraviado OK")


if __name__ == "__main__":
    test_consultar_datos_envios()
    test_consultar_politicas()
    print("\nTodas las pruebas offline pasaron correctamente.")
