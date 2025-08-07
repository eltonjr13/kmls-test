from pyproj import Transformer
import xml.etree.ElementTree as ET
import os
import math
import numpy as np

# --- 1. Dados iniciais ---
# Origem absoluta (UTM Z22L, SIRGAS2000 – EPSG:31981)
origin_utm = (470274.00, 8930976.00)  # M.4

# Rumos e distâncias (faixa central M4->M5->M6->M7)
dist_w = 840.725   # largura da faixa (m)
dist_l = 7839.90   # comprimento da faixa (m)

azi_w_dms = '07°00\'14"NE'
azi_l_dms = '73°36\'06"NE'


def dms_quadrant_to_azimuth(dms_str):
    parts = dms_str.replace(" ", "")
    deg, rest = parts.split("°")
    minu, rest = rest.split("'")
    sec, quad = rest.split('"')
    angle = float(deg) + float(minu)/60 + float(sec)/3600
    quad = quad.upper()
    if quad == "NE":   az = angle
    elif quad == "NW": az = 360 - angle
    elif quad == "SE": az = 180 - angle
    elif quad == "SW": az = 180 + angle
    else: raise ValueError(f"Quadrante desconhecido: {quad}")
    return az

# --- 3. Calcula vetores de deslocamento ---
az_w = dms_quadrant_to_azimuth(azi_w_dms)
az_l = dms_quadrant_to_azimuth(azi_l_dms)
vw = np.array([math.sin(math.radians(az_w))*dist_w,
               math.cos(math.radians(az_w))*dist_w])
vl = np.array([math.sin(math.radians(az_l))*dist_l,
               math.cos(math.radians(az_l))*dist_l])

# --- 4. Gera polígonos das 5 faixas ---
strips_utm = []
for i in range(-2, 3):
    bl = np.array(origin_utm) + i * vw
    br = bl + vw
    tr = br + vl
    tl = bl + vl
    strips_utm.append([tuple(bl), tuple(br), tuple(tr), tuple(tl)])

# --- 5. Configura o transformador UTM(Zona22L EPSG:31981) -> LatLon (EPSG:4326) ---
transformer = Transformer.from_crs("EPSG:31981", "EPSG:4326", always_xy=True)

# --- 6. Monta e salva o KML ---
kml = ET.Element('kml', xmlns="http://www.opengis.net/kml/2.2")
doc = ET.SubElement(kml, 'Document')
for idx, coords in enumerate(strips_utm, start=1):
    pm = ET.SubElement(doc, 'Placemark')
    ET.SubElement(pm, 'name').text = f'Faixa {idx}'
    poly = ET.SubElement(pm, 'Polygon')
    outer = ET.SubElement(poly, 'outerBoundaryIs')
    lr = ET.SubElement(outer, 'LinearRing')
    coords_el = ET.SubElement(lr, 'coordinates')
    coord_lines = []
    for easting, northing in coords + [coords[0]]:
        lon, lat = transformer.transform(easting, northing)
        coord_lines.append(f"{lon:.6f},{lat:.6f},0")
    coords_el.text = "\n              ".join(coord_lines)

output_path = "faixas_rio_prata_strips.kml"
os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
tree = ET.ElementTree(kml)
tree.write(output_path, encoding="utf-8", xml_declaration=True)

print(f"KML com faixas gerado em: {output_path}")
