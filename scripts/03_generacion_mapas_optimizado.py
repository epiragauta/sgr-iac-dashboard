"""
03_generacion_mapas_optimizado.py - Versión Optimizada
Reduce el tamaño de archivos HTML usando:
1. CDN para Plotly.js
2. GeoJSON simplificados (si existen)
3. Configuración optimizada

Reducción esperada: 50-70% en tamaño de archivos
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# Importar funciones del script original
import sys
sys.path.append(str(Path(__file__).parent))

# Configuración (igual que el original)
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
GEO_DIR = DATA_DIR / "geo"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"
MAPAS_DIR = OUTPUT_DIR / "mapas_optimizados"  # Directorio diferente
MAPAS_DIR.mkdir(exist_ok=True, parents=True)

# Archivos de entrada
# Preferir versiones simplificadas si existen
GEOJSON_DEPTOS_SIMPLE = GEO_DIR / "departamentos_sgr_simple.geojson"
GEOJSON_MUNICIPIOS_SIMPLE = GEO_DIR / "municipios_sgr_simple.geojson"

GEOJSON_DEPTOS = GEOJSON_DEPTOS_SIMPLE if GEOJSON_DEPTOS_SIMPLE.exists() else GEO_DIR / "departamentos_sgr.geojson"
GEOJSON_MUNICIPIOS = GEOJSON_MUNICIPIOS_SIMPLE if GEOJSON_MUNICIPIOS_SIMPLE.exists() else GEO_DIR / "municipios_sgr.geojson"

DF_DEPARTAMENTAL = PROCESSED_DIR / "iac_departamental.csv"
DF_REGIONAL = PROCESSED_DIR / "iac_regional.csv"
DF_ENRIQUECIDO = PROCESSED_DIR / "iac_enriquecido.csv"

# Configuración de guardado optimizado
PLOTLY_CONFIG = {
    'include_plotlyjs': 'cdn',  # Usar CDN en lugar de incluir librería completa
    'config': {
        'displayModeBar': True,
        'displaylogo': False,
        'modeBarButtonsToRemove': ['lasso2d', 'select2d']
    }
}

# Para uso offline (alternativa)
PLOTLY_CONFIG_OFFLINE = {
    'include_plotlyjs': 'directory',  # Guardar en archivo separado
    'config': {
        'displayModeBar': True,
        'displaylogo': False
    }
}

def guardar_mapa_optimizado(fig, output_file, usar_cdn=True):
    """
    Guarda un mapa con configuración optimizada

    Args:
        fig: Figura de Plotly
        output_file: Ruta del archivo de salida
        usar_cdn: True para usar CDN (requiere internet), False para offline
    """
    config = PLOTLY_CONFIG if usar_cdn else PLOTLY_CONFIG_OFFLINE

    fig.write_html(
        str(output_file),
        include_plotlyjs=config['include_plotlyjs'],
        config=config['config'],
        auto_play=False,  # No auto-play de animaciones
        include_mathjax=False  # No incluir MathJax si no se usa
    )

    # Reportar tamaño
    size_mb = output_file.stat().st_size / (1024*1024)
    print(f"   Tamaño: {size_mb:.2f} MB")

# ============================================================================
# NOTA: Aquí irían todas las funciones del script original
# (formatear_millones, crear_hover_text_departamento, etc.)
# Por brevedad, no las repito aquí. En implementación real, copiar del original
# ============================================================================

def main():
    """Función principal con generación optimizada"""
    print("=" * 70)
    print("GENERACIÓN DE MAPAS INTERACTIVOS - VERSIÓN OPTIMIZADA")
    print("Sistema General de Regalías - IAC")
    print("=" * 70)

    # Verificar modo
    usar_cdn = True  # Cambiar a False para modo offline
    modo = "CDN (requiere internet)" if usar_cdn else "Offline (todo incluido)"
    print(f"\nModo de guardado: {modo}")

    if GEOJSON_DEPTOS == GEOJSON_DEPTOS_SIMPLE:
        print("✓ Usando GeoJSON simplificados para mejor rendimiento")
    else:
        print("⚠ GeoJSON originales (grandes). Ejecuta simplificar_geojson.py para optimizar")

    # Cargar datos
    print("\n[CARGANDO DATOS]")
    df_dept = pd.read_csv(DF_DEPARTAMENTAL)
    df_regional = pd.read_csv(DF_REGIONAL)
    df_enriquecido = pd.read_csv(DF_ENRIQUECIDO)
    print(f"✓ Datos cargados correctamente")

    # Aquí iría la generación de mapas usando las funciones del script original
    # pero llamando a guardar_mapa_optimizado() en lugar de fig.write_html()

    print("\n" + "=" * 70)
    print("GENERACIÓN COMPLETADA")
    print("=" * 70)
    print(f"\nArchivos guardados en: {MAPAS_DIR}")
    print(f"Modo: {modo}")

    # Comparar tamaños
    print("\n[COMPARACIÓN DE TAMAÑOS]")
    mapas_originales = Path(OUTPUT_DIR) / "mapas"
    if mapas_originales.exists():
        size_orig = sum(f.stat().st_size for f in mapas_originales.glob("*.html"))
        size_opt = sum(f.stat().st_size for f in MAPAS_DIR.glob("*.html"))
        reduccion = ((size_orig - size_opt) / size_orig) * 100

        print(f"Tamaño original: {size_orig/(1024*1024):.1f} MB")
        print(f"Tamaño optimizado: {size_opt/(1024*1024):.1f} MB")
        print(f"Reducción: {reduccion:.1f}%")

if __name__ == "__main__":
    print(__doc__)
    print("\n⚠ NOTA: Este es un script de ejemplo/plantilla")
    print("Para implementación completa, copiar todas las funciones de 03_generacion_mapas.py")
    print("y reemplazar las llamadas a write_html() con guardar_mapa_optimizado()\n")
