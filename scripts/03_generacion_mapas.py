"""
03_generacion_mapas.py - Generación de Mapas Interactivos
Sistema General de Regalías - Instrucciones de Abono a Cuenta (IAC)

Objetivo:
- Crear mapas coropléticos interactivos con Plotly
- Generar mapas a diferentes niveles: nacional, regional, departamental, municipal
- Implementar tooltips detallados con desglose de fondos
- Crear mapas temáticos por categoría y fondo específico

OPTIMIZACIÓN (Mayo 2026):
- Archivos HTML optimizados usando CDN para Plotly.js
- Reducción de tamaño: ~50-60% (de ~5.7 MB a ~2.5 MB por mapa)
- Requiere conexión a Internet para visualizar los mapas
- Total del directorio: ~40 MB → ~15-18 MB

Autor: Análisis SGR-IAC
Fecha: Mayo 2026
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
GEO_DIR = DATA_DIR / "geo"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"
MAPAS_DIR = OUTPUT_DIR / "mapas"
MAPAS_DIR.mkdir(exist_ok=True, parents=True)

# Archivos de entrada
GEOJSON_DEPTOS = GEO_DIR / "departamentos_sgr.geojson"
GEOJSON_MUNICIPIOS = GEO_DIR / "municipios_sgr.geojson"
DF_DEPARTAMENTAL = PROCESSED_DIR / "iac_departamental.csv"
DF_REGIONAL = PROCESSED_DIR / "iac_regional.csv"
DF_ENRIQUECIDO = PROCESSED_DIR / "iac_enriquecido.csv"

# Configuración de colores
COLOR_SCALE = "YlOrRd"  # Amarillo-Naranja-Rojo para recursos
COLOR_SCALE_DIVERGING = "RdYlGn"  # Rojo-Amarillo-Verde para comparaciones

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def formatear_millones(valor):
    """Formatea un valor en millones de pesos"""
    if pd.isna(valor) or valor == 0:
        return "$0"
    mmm = valor / 1_000_000
    if mmm >= 1000:
        return f"${mmm:,.0f} MMM"
    elif mmm >= 1:
        return f"${mmm:,.2f} MMM"
    else:
        millones = valor / 1_000_000
        return f"${millones:,.2f} M"

def crear_hover_text_departamento(row):
    """Crea el texto de tooltip para un departamento"""
    texto = f"<b>{row['Departamento']}</b><br>"
    texto += f"<b>Total: {formatear_millones(row['Total'])}</b><br>"
    texto += f"Región: {row['Region_SGR']}<br>"
    texto += f"Entidades: {int(row['Num_Entidades'])}<br>"
    texto += "<br><b>Por categoría:</b><br>"

    categorias = [
        ('Total_Inversión', 'Inversión'),
        ('Total_Ahorro', 'Ahorro'),
        ('Total_No_Aforados', 'No Aforados'),
        ('Total_Otros', 'Otros')
    ]

    for col, nombre in categorias:
        if col in row and pd.notna(row[col]) and row[col] > 0:
            texto += f"  • {nombre}: {formatear_millones(row[col])}<br>"

    return texto

def crear_hover_text_municipio(row):
    """Crea el texto de tooltip para un municipio"""
    texto = f"<b>{row['Entidad']}</b><br>"
    texto += f"Departamento: {row['Departamento']}<br>"
    texto += f"<b>Total: {formatear_millones(row['Total'])}</b><br>"

    # Mostrar solo fondos con valores > 0
    fondos_principales = []
    cols_fondos = [col for col in row.index if col not in
                   ['Cod. Depto', 'Departamento', 'Cod. Entidad', 'Entidad', 'Total', 'Cod_Depto_Norm',
                    'Cod_Entidad_Norm', 'Tipo_Entidad', 'Region_SGR', 'Num_Fondos_Activos',
                    'Indice_Concentracion', 'Pct_Total'] and
                   not col.startswith('Total_')]

    for col in cols_fondos:
        if pd.notna(row[col]) and row[col] > 0:
            fondos_principales.append((col, row[col]))

    # Ordenar por valor descendente y tomar los top 5
    fondos_principales.sort(key=lambda x: x[1], reverse=True)

    if fondos_principales:
        texto += "<br><b>Principales fondos:</b><br>"
        for i, (fondo, valor) in enumerate(fondos_principales[:5], 1):
            # Abreviar nombre del fondo
            nombre_corto = fondo.replace('Asignaciones Directas', 'AD').replace('Inversión', 'Inv.')
            if len(nombre_corto) > 40:
                nombre_corto = nombre_corto[:37] + "..."
            texto += f"  {i}. {nombre_corto}: {formatear_millones(valor)}<br>"

    return texto

# ============================================================================
# FUNCIONES DE CREACIÓN DE MAPAS
# ============================================================================

def crear_mapa_nacional_departamentos(df_dept, geojson_file, columna='Total', titulo='Total Recursos SGR'):
    """Crea mapa nacional coloreado por departamentos"""
    print(f"   >> Creando mapa: {titulo}...")

    # Cargar GeoJSON
    with open(geojson_file, 'r', encoding='utf-8') as f:
        geojson = json.load(f)

    # Preparar datos
    df = df_dept.copy()

    # Extraer código de 2 dígitos para hacer match con GeoJSON
    # Normalizar a 5 dígitos con ceros a la izquierda antes de extraer los 2 primeros
    df['Cod_2dig'] = df['Cod_Depto_Norm'].astype(str).str.zfill(5).str[:2]

    # Crear hover text personalizado
    df['hover_text'] = df.apply(crear_hover_text_departamento, axis=1)

    # Determinar escala de color (usar logarítmica si hay mucha variación)
    valores = df[columna].dropna()
    if len(valores) > 0:
        rango_max = valores.max()
        rango_min = valores[valores > 0].min() if (valores > 0).any() else 0

        usar_log = (rango_max / rango_min) > 100 if rango_min > 0 else False
    else:
        usar_log = False

    # Crear figura
    fig = go.Figure()

    # Añadir mapa coroplético
    fig.add_trace(go.Choropleth(
        geojson=geojson,
        locations=df['Cod_2dig'],
        z=np.log10(df[columna] + 1) if usar_log else df[columna],
        featureidkey="properties.dpto_ccdgo",
        colorscale=COLOR_SCALE,
        text=df['hover_text'],
        hovertemplate='%{text}<extra></extra>',
        marker_line_color='white',
        marker_line_width=0.5,
        colorbar=dict(
            title=dict(
                text="Recursos<br>(MMM COP)" if not usar_log else "Log10<br>Recursos",
                side="right"
            ),
            thickness=15,
            len=0.7,
            x=1.02
        )
    ))

    # Configurar layout
    fig.update_geos(
        fitbounds="locations",
        visible=False,
        showcountries=False,
        showcoastlines=False,
        showland=False,
        projection_type="mercator"
    )

    fig.update_layout(
        title=dict(
            text=f"<b>{titulo}</b><br><sub>Sistema General de Regalías - Distribución por Departamento</sub>",
            x=0.5,
            xanchor='center',
            font=dict(size=20)
        ),
        geo=dict(
            center=dict(lat=4.5, lon=-74),
            projection_scale=4.5
        ),
        height=700,
        margin=dict(l=0, r=0, t=80, b=0),
        font=dict(family="Arial, sans-serif")
    )

    return fig

def crear_mapa_regional(df_regional):
    """Crea visualización de datos por región SGR"""
    print("   >> Creando mapa regional...")

    # Filtrar regiones válidas (sin "Sin Región")
    df = df_regional[df_regional['Region_SGR'] != 'Sin Región'].copy()

    # Ordenar por total
    df = df.sort_values('Total', ascending=True)

    # Crear gráfico de barras horizontales interactivo
    fig = go.Figure()

    # Crear hover text
    hover_texts = []
    for _, row in df.iterrows():
        texto = f"<b>{row['Region_SGR']}</b><br>"
        texto += f"<b>Total: {formatear_millones(row['Total'])}</b><br>"
        texto += f"Entidades: {int(row['Num_Entidades'])}<br>"
        texto += f"Participación: {row['Pct_Total']:.2f}%<br>"
        texto += "<br><b>Por categoría:</b><br>"

        categorias = [
            ('Total_Inversión', 'Inversión'),
            ('Total_Ahorro', 'Ahorro'),
            ('Total_No_Aforados', 'No Aforados'),
            ('Total_Otros', 'Otros')
        ]

        for col, nombre in categorias:
            if col in row and pd.notna(row[col]) and row[col] > 0:
                texto += f"  • {nombre}: {formatear_millones(row[col])}<br>"

        hover_texts.append(texto)

    # Colores por región
    colores_regiones = {
        'Caribe': '#FF6B6B',
        'Pacífico': '#4ECDC4',
        'Andina': '#45B7D1',
        'Orinoquía': '#FFA07A',
        'Amazonía': '#98D8C8',
        'Insular': '#F7DC6F'
    }

    colors = [colores_regiones.get(region, '#95A5A6') for region in df['Region_SGR']]

    fig.add_trace(go.Bar(
        x=df['Total'] / 1_000_000,  # Convertir a MMM
        y=df['Region_SGR'],
        orientation='h',
        marker=dict(color=colors),
        text=[formatear_millones(val) for val in df['Total']],
        textposition='outside',
        hovertemplate='%{customdata}<extra></extra>',
        customdata=hover_texts
    ))

    fig.update_layout(
        title=dict(
            text="<b>Distribución de Recursos SGR por Región</b><br><sub>Total en Miles de Millones de Pesos (MMM COP)</sub>",
            x=0.5,
            xanchor='center',
            font=dict(size=20)
        ),
        xaxis=dict(
            title="Recursos (MMM COP)",
            showgrid=True,
            gridcolor='lightgray'
        ),
        yaxis=dict(
            title="Región SGR",
            showgrid=False
        ),
        height=500,
        margin=dict(l=150, r=100, t=100, b=50),
        font=dict(family="Arial, sans-serif"),
        plot_bgcolor='white',
        showlegend=False
    )

    return fig

def crear_mapa_municipal_nacional(df_enriquecido, geojson_file, columna='Total', titulo='Total Recursos'):
    """Crea mapa de calor con todos los municipios de Colombia"""
    print(f"   >> Creando mapa municipal nacional: {titulo}...")

    # Cargar GeoJSON
    with open(geojson_file, 'r', encoding='utf-8') as f:
        geojson = json.load(f)

    # Filtrar solo municipios
    df = df_enriquecido[df_enriquecido['Tipo_Entidad'].isin(['Municipio', 'Distrito Capital'])].copy()

    # Crear hover text
    df['hover_text'] = df.apply(crear_hover_text_municipio, axis=1)

    # Usar escala logarítmica para manejar la gran variación
    df['z_value'] = np.log10(df[columna] + 1)

    # Crear figura
    fig = go.Figure()

    fig.add_trace(go.Choropleth(
        geojson=geojson,
        locations=df['Cod_Entidad_Norm'],
        z=df['z_value'],
        featureidkey="properties.Cod_Entidad_Norm",
        colorscale=COLOR_SCALE,
        text=df['hover_text'],
        hovertemplate='%{text}<extra></extra>',
        marker_line_color='white',
        marker_line_width=0.1,
        colorbar=dict(
            title=dict(
                text="Log10<br>Recursos",
                side="right"
            ),
            thickness=15,
            len=0.7,
            x=1.02
        )
    ))

    # Configurar layout
    fig.update_geos(
        fitbounds="locations",
        visible=False,
        showcountries=False,
        showcoastlines=False,
        showland=False,
        projection_type="mercator"
    )

    fig.update_layout(
        title=dict(
            text=f"<b>{titulo} - Nivel Municipal</b><br><sub>Sistema General de Regalías - {len(df):,} Municipios (Escala Logarítmica)</sub>",
            x=0.5,
            xanchor='center',
            font=dict(size=20)
        ),
        geo=dict(
            center=dict(lat=4.5, lon=-74),
            projection_scale=4.5
        ),
        height=800,
        margin=dict(l=0, r=0, t=80, b=0),
        font=dict(family="Arial, sans-serif")
    )

    return fig

def crear_mapas_departamentales_individuales(df_enriquecido, geojson_file):
    """Crea mapas individuales para cada departamento mostrando sus municipios"""
    print("   >> Creando mapas departamentales individuales...")

    # Cargar GeoJSON
    with open(geojson_file, 'r', encoding='utf-8') as f:
        geojson = json.load(f)

    # Filtrar solo municipios
    df_municipios = df_enriquecido[df_enriquecido['Tipo_Entidad'].isin(['Municipio', 'Distrito Capital'])].copy()

    # Crear hover text
    df_municipios['hover_text'] = df_municipios.apply(crear_hover_text_municipio, axis=1)

    # Obtener lista de departamentos únicos
    departamentos = df_municipios['Departamento'].unique()

    # Directorio para mapas departamentales
    mapas_dept_dir = MAPAS_DIR / "departamentales"
    mapas_dept_dir.mkdir(exist_ok=True)

    mapas_creados = []

    # Crear solo los primeros 10 departamentos más importantes para el ejemplo
    # (puedes cambiar esto para generar todos)
    df_top_dept = df_municipios.groupby('Departamento')['Total'].sum().nlargest(10).index

    for departamento in df_top_dept:
        # Filtrar municipios del departamento
        df_dept = df_municipios[df_municipios['Departamento'] == departamento].copy()

        if len(df_dept) == 0:
            continue

        # Calcular z_value (logarítmico)
        df_dept['z_value'] = np.log10(df_dept['Total'] + 1)

        # Crear figura
        fig = go.Figure()

        fig.add_trace(go.Choropleth(
            geojson=geojson,
            locations=df_dept['Cod_Entidad_Norm'],
            z=df_dept['z_value'],
            featureidkey="properties.Cod_Entidad_Norm",
            colorscale=COLOR_SCALE,
            text=df_dept['hover_text'],
            hovertemplate='%{text}<extra></extra>',
            marker_line_color='white',
            marker_line_width=0.5,
            colorbar=dict(
                title=dict(
                    text="Log10<br>Recursos",
                    side="right"
                ),
                thickness=15,
                len=0.7,
                x=1.02
            )
        ))

        # Configurar layout
        fig.update_geos(
            fitbounds="locations",
            visible=False,
            showcountries=False,
            showcoastlines=False,
            showland=False,
            projection_type="mercator"
        )

        total_dept = df_dept['Total'].sum()

        fig.update_layout(
            title=dict(
                text=f"<b>{departamento}</b><br><sub>Total: {formatear_millones(total_dept)} - {len(df_dept)} Municipios</sub>",
                x=0.5,
                xanchor='center',
                font=dict(size=18)
            ),
            height=600,
            margin=dict(l=0, r=0, t=80, b=0),
            font=dict(family="Arial, sans-serif")
        )

        # Guardar (optimizado con CDN)
        nombre_archivo = f"mapa_{departamento.lower().replace(' ', '_')}.html"
        output_file = mapas_dept_dir / nombre_archivo
        fig.write_html(str(output_file), include_plotlyjs='cdn')

        mapas_creados.append(output_file)

    print(f"      [OK] {len(mapas_creados)} mapas departamentales creados")
    return mapas_creados

def crear_mapa_por_categoria(df_dept, geojson_file, categoria='Inversión'):
    """Crea mapa temático por categoría de fondo"""
    print(f"   >> Creando mapa de categoría: {categoria}...")

    columna = f'Total_{categoria.replace(" ", "_")}'

    if columna not in df_dept.columns:
        print(f"      [!] Columna {columna} no encontrada")
        return None

    return crear_mapa_nacional_departamentos(
        df_dept,
        geojson_file,
        columna=columna,
        titulo=f'Recursos de {categoria}'
    )

def crear_mapa_participacion_porcentual(df_dept, geojson_file):
    """Crea mapa de participación porcentual"""
    print("   >> Creando mapa de participación porcentual...")

    # Cargar GeoJSON
    with open(geojson_file, 'r', encoding='utf-8') as f:
        geojson = json.load(f)

    df = df_dept.copy()

    # Extraer código de 2 dígitos para hacer match con GeoJSON
    # Normalizar a 5 dígitos con ceros a la izquierda antes de extraer los 2 primeros
    df['Cod_2dig'] = df['Cod_Depto_Norm'].astype(str).str.zfill(5).str[:2]

    # Crear hover text personalizado
    hover_texts = []
    for _, row in df.iterrows():
        texto = f"<b>{row['Departamento']}</b><br>"
        texto += f"Total: {formatear_millones(row['Total'])}<br>"
        texto += f"<b>Participación: {row['Pct_Total']:.2f}%</b><br>"
        texto += f"Región: {row['Region_SGR']}<br>"
        hover_texts.append(texto)

    # Crear figura
    fig = go.Figure()

    fig.add_trace(go.Choropleth(
        geojson=geojson,
        locations=df['Cod_2dig'],
        z=df['Pct_Total'],
        featureidkey="properties.dpto_ccdgo",
        colorscale=COLOR_SCALE,
        text=hover_texts,
        hovertemplate='%{text}<extra></extra>',
        marker_line_color='white',
        marker_line_width=0.5,
        colorbar=dict(
            title=dict(
                text="Participación<br>(%)",
                side="right"
            ),
            thickness=15,
            len=0.7,
            x=1.02,
            ticksuffix='%'
        )
    ))

    fig.update_geos(
        fitbounds="locations",
        visible=False,
        showcountries=False,
        showcoastlines=False,
        showland=False,
        projection_type="mercator"
    )

    fig.update_layout(
        title=dict(
            text="<b>Participación Porcentual por Departamento</b><br><sub>% del Total de Recursos SGR Distribuidos</sub>",
            x=0.5,
            xanchor='center',
            font=dict(size=20)
        ),
        geo=dict(
            center=dict(lat=4.5, lon=-74),
            projection_scale=4.5
        ),
        height=700,
        margin=dict(l=0, r=0, t=80, b=0),
        font=dict(family="Arial, sans-serif")
    )

    return fig

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal"""

    print("\n" + "="*80)
    print("GENERACIÓN DE MAPAS INTERACTIVOS - SGR IAC")
    print("="*80 + "\n")

    # Cargar datos
    print(">> Cargando datos...")
    df_dept = pd.read_csv(DF_DEPARTAMENTAL)
    df_regional = pd.read_csv(DF_REGIONAL)
    df_enriquecido = pd.read_csv(DF_ENRIQUECIDO, dtype={'Cod_Entidad_Norm': str})
    print("   [OK] Datos cargados")

    # Verificar archivos GeoJSON
    if not GEOJSON_DEPTOS.exists():
        print(f"   [!] ERROR: GeoJSON de departamentos no encontrado: {GEOJSON_DEPTOS}")
        return

    if not GEOJSON_MUNICIPIOS.exists():
        print(f"   [!] ERROR: GeoJSON de municipios no encontrado: {GEOJSON_MUNICIPIOS}")
        return

    print("\n>> Generando mapas...")

    # 1. Mapa nacional por departamentos - Total
    print("\n[1/8] Mapa Nacional - Total Recursos")
    fig1 = crear_mapa_nacional_departamentos(df_dept, GEOJSON_DEPTOS)
    output1 = MAPAS_DIR / "mapa_nacional_departamentos_total.html"
    fig1.write_html(str(output1), include_plotlyjs='cdn')
    print(f"   [OK] Guardado: {output1}")

    # 2. Mapa regional
    print("\n[2/8] Mapa Regional")
    fig2 = crear_mapa_regional(df_regional)
    output2 = MAPAS_DIR / "mapa_regional.html"
    fig2.write_html(str(output2), include_plotlyjs='cdn')
    print(f"   [OK] Guardado: {output2}")

    # 3. Mapa municipal nacional
    print("\n[3/8] Mapa Municipal Nacional")
    fig3 = crear_mapa_municipal_nacional(df_enriquecido, GEOJSON_MUNICIPIOS)
    output3 = MAPAS_DIR / "mapa_municipal_nacional.html"
    fig3.write_html(str(output3), include_plotlyjs='cdn')
    print(f"   [OK] Guardado: {output3}")

    # 4. Mapa por categoría - Inversión
    print("\n[4/8] Mapa por Categoría - Inversión")
    fig4 = crear_mapa_por_categoria(df_dept, GEOJSON_DEPTOS, 'Inversión')
    if fig4:
        output4 = MAPAS_DIR / "mapa_nacional_inversion.html"
        fig4.write_html(str(output4), include_plotlyjs='cdn')
        print(f"   [OK] Guardado: {output4}")

    # 5. Mapa por categoría - Ahorro
    print("\n[5/8] Mapa por Categoría - Ahorro")
    fig5 = crear_mapa_por_categoria(df_dept, GEOJSON_DEPTOS, 'Ahorro')
    if fig5:
        output5 = MAPAS_DIR / "mapa_nacional_ahorro.html"
        fig5.write_html(str(output5), include_plotlyjs='cdn')
        print(f"   [OK] Guardado: {output5}")

    # 6. Mapa de participación porcentual
    print("\n[6/8] Mapa de Participación Porcentual")
    fig6 = crear_mapa_participacion_porcentual(df_dept, GEOJSON_DEPTOS)
    output6 = MAPAS_DIR / "mapa_participacion_porcentual.html"
    fig6.write_html(str(output6), include_plotlyjs='cdn')
    print(f"   [OK] Guardado: {output6}")

    # 7. Mapas departamentales individuales (Top 10)
    print("\n[7/8] Mapas Departamentales Individuales (Top 10)")
    mapas_dept = crear_mapas_departamentales_individuales(df_enriquecido, GEOJSON_MUNICIPIOS)

    # 8. Crear índice HTML con todos los mapas
    print("\n[8/8] Creando índice de mapas...")
    crear_indice_mapas()

    print("\n" + "="*80)
    print("[OK] GENERACIÓN DE MAPAS COMPLETADA")
    print("="*80)
    print(f"\n[*] Mapas generados en: {MAPAS_DIR}")
    print(f"[*] Abre 'indice_mapas.html' en un navegador para ver todos los mapas")
    print("\n")

def crear_indice_mapas():
    """Crea un archivo HTML índice con enlaces a todos los mapas"""

    # Listar todos los mapas generados
    mapas_principales = [
        ("mapa_nacional_departamentos_total.html", "Mapa Nacional - Total Recursos", "Distribución total de recursos SGR por departamento"),
        ("mapa_regional.html", "Distribución Regional", "Recursos SGR agregados por región"),
        ("mapa_municipal_nacional.html", "Mapa Municipal Nacional", "Todos los municipios de Colombia"),
        ("mapa_nacional_inversion.html", "Recursos de Inversión", "Distribución de fondos de inversión"),
        ("mapa_nacional_ahorro.html", "Recursos de Ahorro", "Distribución de fondos de ahorro (FAE + FONPET)"),
        ("mapa_participacion_porcentual.html", "Participación Porcentual", "% de participación por departamento"),
    ]

    html = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mapas Interactivos - SGR IAC</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }

        h1 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 2.5em;
            text-align: center;
        }

        .subtitle {
            text-align: center;
            color: #7f8c8d;
            margin-bottom: 40px;
            font-size: 1.1em;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }

        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }

        .stat-value {
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }

        .stat-label {
            font-size: 0.9em;
            opacity: 0.9;
        }

        .mapas-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 25px;
            margin-top: 30px;
        }

        .mapa-card {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 25px;
            transition: transform 0.3s, box-shadow 0.3s;
            cursor: pointer;
            border: 2px solid transparent;
        }

        .mapa-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.15);
            border-color: #667eea;
        }

        .mapa-card h3 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 1.3em;
        }

        .mapa-card p {
            color: #7f8c8d;
            margin-bottom: 15px;
            font-size: 0.95em;
        }

        .mapa-card a {
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 25px;
            border-radius: 5px;
            text-decoration: none;
            transition: opacity 0.3s;
            font-weight: 500;
        }

        .mapa-card a:hover {
            opacity: 0.9;
        }

        .section-title {
            color: #2c3e50;
            font-size: 1.8em;
            margin-top: 40px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }

        .departamentales {
            background: #e8f4f8;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
        }

        .departamentales ul {
            list-style: none;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 10px;
            margin-top: 15px;
        }

        .departamentales li {
            background: white;
            padding: 10px 15px;
            border-radius: 5px;
            transition: background 0.3s;
        }

        .departamentales li:hover {
            background: #667eea;
        }

        .departamentales a {
            color: #2c3e50;
            text-decoration: none;
            font-weight: 500;
        }

        .departamentales li:hover a {
            color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Mapas Interactivos SGR-IAC</h1>
        <p class="subtitle">Sistema General de Regalías - Instrucciones de Abono a Cuenta</p>

        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">$1,032</div>
                <div class="stat-label">Billones COP Distribuidos</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">1,195</div>
                <div class="stat-label">Entidades Beneficiarias</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">33</div>
                <div class="stat-label">Departamentos</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">1,102</div>
                <div class="stat-label">Municipios</div>
            </div>
        </div>

        <h2 class="section-title">Mapas Principales</h2>

        <div class="mapas-grid">
"""

    for archivo, titulo, descripcion in mapas_principales:
        html += f"""
            <div class="mapa-card">
                <h3>{titulo}</h3>
                <p>{descripcion}</p>
                <a href="{archivo}" target="_blank">Ver Mapa →</a>
            </div>
"""

    html += """
        </div>

        <h2 class="section-title">Mapas Departamentales</h2>

        <div class="departamentales">
            <p><strong>Mapas individuales por departamento mostrando distribución municipal:</strong></p>
            <ul>
"""

    # Listar mapas departamentales
    mapas_dept_dir = MAPAS_DIR / "departamentales"
    if mapas_dept_dir.exists():
        for archivo in sorted(mapas_dept_dir.glob("*.html")):
            nombre_dept = archivo.stem.replace("mapa_", "").replace("_", " ").title()
            html += f'                <li><a href="departamentales/{archivo.name}" target="_blank">{nombre_dept}</a></li>\n'

    html += """
            </ul>
        </div>

        <div style="margin-top: 50px; text-align: center; color: #7f8c8d; font-size: 0.9em;">
            <p>Generado automáticamente - Sistema de Análisis SGR-IAC</p>
            <p>Fecha: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
        </div>
    </div>
</body>
</html>
"""

    # Guardar índice
    output_file = MAPAS_DIR / "indice_mapas.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"   [OK] Índice creado: {output_file}")

if __name__ == "__main__":
    main()
