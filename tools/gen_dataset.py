# -*- coding: utf-8 -*-
"""Histogram_Dataset.xlsx: datos de ejemplo de Histogram Pro (Begudes Nord, empresa ficticia de bebidas).

Una fila por pedido, para el pozo Detail (rows). Columnas pensadas para los pozos:
  Order ID -> Detail (rows) · Delivery days / Cases -> Values · Plant / Channel -> Small multiples
  Note -> Annotation (Pro): texto en unos pocos pedidos, vacío en el resto.
Determinista (semilla fija): el mismo fichero cada vez.
"""
import os, random
from openpyxl import Workbook

R = random.Random(17)
PLANTAS = [("Barcelona", 0.0), ("Madrid", 0.4), ("Sevilla", 0.9), ("Valencia", 0.2)]
NOTAS = {"Sevilla": "Supplier strike, week 14", "Madrid": "New warehouse opened"}
wb = Workbook(); ws = wb.active; ws.title = "Orders"
ws.append(["Order ID", "Order date", "Plant", "Channel", "Delivery days", "Cases", "Note"])
filas = []
for k in range(5000):
    planta, retraso = PLANTAS[k % 4]
    canal = "Horeca" if R.random() < 0.67 else "Retail"
    dias = max(0.5, round(R.gauss(5.0 + retraso, 1.3), 1))
    cajas = round(max(1, R.lognormvariate(0, 0.45) * (14 if canal == "Horeca" else 31)), 1)
    filas.append([f"BN-{k + 1:05d}", f"2026-{1 + k % 12:02d}-{1 + k % 28:02d}", planta, canal, dias, cajas, None])
# Notas: el pedido más lento de Sevilla y de Madrid (en la cola) y uno normal de Barcelona (en el centro).
for planta, texto in NOTAS.items():
    max((f for f in filas if f[2] == planta), key=lambda f: f[4])[6] = texto
next(f for f in filas if f[2] == "Barcelona" and abs(f[4] - 5.0) < 0.05)[6] = "Pilot route, new van"
for f in filas:
    ws.append(f)
notas_puestas = [f for f in filas if f[6]]
for col, w in zip("ABCDEFG", (11, 12, 11, 10, 13, 8, 28)):
    ws.column_dimensions[col].width = w
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Histogram_Dataset.xlsx")
wb.save(out)
print(out, "·", len(notas_puestas), "notas")
