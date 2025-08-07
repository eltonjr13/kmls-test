from pyproj import Transformer
import xml.etree.ElementTree as ET
import numpy as np
import math
import os

# === 1) PARÂMETROS INICIAIS ===
# Coordenada absoluta do marco M4 (UTM Zona 22S, SIRGAS2000)
origin_utm = np.array([470274.00, 8930976.00])  # [Easting, Northing]

# Largura entre marcos consecutivos (em metros)
step = 840.725

# Rumo do alinhamento M4->M5 (DMS + Quadrante)
azi_dms = '07°00\'14"NE'

# === 2) CONVERTER DMS+Quadrante em azimute (° clockwise a partir do Norte) ===
def dms_to_azimuth(dms: str) -> float:
    s = dms.replace(" ", "")
    deg, rest = s.split("°")
    minu, rest = rest.split("'")
    sec, quad = rest.split('"')
    angle = float(deg) + float(minu)/60 + float(sec)/3600
    quad = quad.upper()
    if quad == "NE":   return angle
    if quad == "NW":   return 360 - angle
    if quad == "SE":   return 180 - angle
    if quad == "SW":   return 180 + angle
    raise ValueError(f"Quadrante desconhecido: {quad}")

az = dms_to_azimuth(azi_dms)
# Vetor unitário de deslocamento
vx = math.sin(math.radians(az))
vy = math.cos(math.radians(az))
step_vec = np.array([vx*step, vy*step])

# === 3) GERA PONTOS M1…M6 EM UTM ===
# M4 é o índice 0, M5=+1, M6=+2, M3=-1, M2=-2, M1=-3
offsets = {f"M{n}": idx for n, idx in zip(range(1,7), [-3, -2, -1, 0, 1, 2])}

utm_points = {}
for name, k in offsets.items():
    utm_points[name] = tuple(origin_utm + k*step_vec)

# Imprime no console
print("Coordenadas UTM (EPSG:31982):")
for name in sorted(utm_points):
    e, n = utm_points[name]
    print(f"  {name}: E = {e:.2f}, N = {n:.2f}")

# === 4) MONTA E SALVA KML ===
# Configura conversão UTM -> LatLon (WGS84)
transformer = Transformer.from_crs("EPSG:31982", "EPSG:4326", always_xy=True)

# Montagem do KML
kml = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
doc = ET.SubElement(kml, "Document")
for name, (e, n) in utm_points.items():
    lon, lat = transformer.transform(e, n)
    pm = ET.SubElement(doc, "Placemark")
    ET.SubElement(pm, "name").text = name
    pt = ET.SubElement(pm, "Point")
    ET.SubElement(pt, "coordinates").text = f"{lon:.6f},{lat:.6f},0"

# Salva o arquivo
output = "pontos_M1_M6.kml"
os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
tree = ET.ElementTree(kml)
tree.write(output, encoding="utf-8", xml_declaration=True)
print(f"\nKML gerado em: {output}")
