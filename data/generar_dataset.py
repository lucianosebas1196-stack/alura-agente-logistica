"""
Genera el dataset sintético de envíos de logística (data/envios.csv).
Correr desde la raíz del proyecto: python data/generar_dataset.py
"""

import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

CIUDADES = [
    "Buenos Aires", "Córdoba", "Rosario", "Mendoza", "La Plata",
    "San Miguel de Tucumán", "Mar del Plata", "Salta", "Santa Fe", "Corrientes",
    "Neuquén", "Bahía Blanca", "Resistencia", "Posadas", "San Juan",
]

TRANSPORTISTAS = ["AndesCargo", "TransParaná", "RutaSur", "LogiExpress", "PampaFlete", "NorteTrans"]

ESTADOS = ["Entregado", "Retrasado", "En tránsito", "Cancelado", "Devuelto"]
PESOS_ESTADO = [0.62, 0.15, 0.13, 0.05, 0.05]

PRODUCTOS = [
    "Electrodomésticos", "Indumentaria", "Insumos médicos", "Autopartes",
    "Alimentos envasados", "Material de construcción", "Electrónica", "Mobiliario",
]


def generar_dataset(n=1500, salida="data/envios.csv"):
    fecha_inicio = datetime(2024, 1, 1)
    filas = []

    for i in range(n):
        origen = random.choice(CIUDADES)
        destino = random.choice([c for c in CIUDADES if c != origen])
        transportista = random.choice(TRANSPORTISTAS)
        estado = np.random.choice(ESTADOS, p=PESOS_ESTADO)
        fecha_envio = fecha_inicio + timedelta(days=random.randint(0, 545))
        tiempo_estimado = random.randint(1, 7)

        if estado == "Retrasado":
            tiempo_real = tiempo_estimado + random.randint(1, 5)
        elif estado == "Entregado":
            tiempo_real = max(1, tiempo_estimado + random.randint(-1, 1))
        else:
            tiempo_real = None

        peso_kg = round(random.uniform(0.5, 500), 2)
        costo_flete = round(peso_kg * random.uniform(80, 250) + random.uniform(500, 3000), 2)
        producto = random.choice(PRODUCTOS)
        calificacion = round(random.uniform(1, 5), 1) if estado == "Entregado" else None

        filas.append({
            "id_envio": f"ENV-{10000 + i}",
            "fecha_envio": fecha_envio.strftime("%Y-%m-%d"),
            "origen": origen,
            "destino": destino,
            "transportista": transportista,
            "producto": producto,
            "peso_kg": peso_kg,
            "costo_flete_ars": costo_flete,
            "tiempo_estimado_dias": tiempo_estimado,
            "tiempo_real_dias": tiempo_real,
            "estado": estado,
            "calificacion_cliente": calificacion,
        })

    df = pd.DataFrame(filas)
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    df.to_csv(salida, index=False, encoding="utf-8")
    print(f"Dataset generado: {salida} ({len(df)} filas)")
    return df


if __name__ == "__main__":
    generar_dataset()
