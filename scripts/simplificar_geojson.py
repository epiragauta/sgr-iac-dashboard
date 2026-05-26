"""
simplificar_geojson.py - Simplificar geometrías GeoJSON para reducir tamaño

Reduce la complejidad de polígonos sin perder la forma visual
usando el algoritmo de Douglas-Peucker (Ramer-Douglas-Peucker)

Uso:
    python simplificar_geojson.py
"""

import json
from pathlib import Path
import geopandas as gpd

BASE_DIR = Path(__file__).parent.parent
GEO_DIR = BASE_DIR / "data" / "geo"

def simplificar_geojson(input_file, output_file, tolerancia=0.01):
    """
    Simplifica un archivo GeoJSON reduciendo el número de puntos

    Args:
        input_file: Archivo GeoJSON original
        output_file: Archivo GeoJSON simplificado
        tolerancia: Nivel de simplificación (mayor = más simple)
                   0.01 = simplificación moderada
                   0.05 = simplificación agresiva
    """
    print(f"Simplificando {input_file.name}...")

    # Leer GeoJSON original
    gdf = gpd.read_file(input_file)

    # Tamaño original
    size_original = input_file.stat().st_size / (1024*1024)
    print(f"  Tamaño original: {size_original:.2f} MB")

    # Simplificar geometrías
    gdf['geometry'] = gdf['geometry'].simplify(
        tolerance=tolerancia,
        preserve_topology=True
    )

    # Guardar
    gdf.to_file(output_file, driver='GeoJSON')

    # Tamaño simplificado
    size_simple = output_file.stat().st_size / (1024*1024)
    reduccion = ((size_original - size_simple) / size_original) * 100

    print(f"  Tamaño simplificado: {size_simple:.2f} MB")
    print(f"  Reducción: {reduccion:.1f}%")
    print(f"  [OK] Guardado en: {output_file}")

if __name__ == "__main__":
    print("=" * 60)
    print("Simplificación de GeoJSON para Mapas Web")
    print("=" * 60)

    # Simplificar departamentos
    input_deptos = GEO_DIR / "departamentos_sgr.geojson"
    output_deptos = GEO_DIR / "departamentos_sgr_simple.geojson"

    if input_deptos.exists():
        simplificar_geojson(input_deptos, output_deptos, tolerancia=0.01)

    print()

    # Simplificar municipios (usar tolerancia mayor por ser más complejos)
    input_mpios = GEO_DIR / "municipios_sgr.geojson"
    output_mpios = GEO_DIR / "municipios_sgr_simple.geojson"

    if input_mpios.exists():
        simplificar_geojson(input_mpios, output_mpios, tolerancia=0.005)

    print("\n[COMPLETADO] Archivos simplificados creados")
    print("Ahora modifica 03_generacion_mapas.py para usar estos archivos")
