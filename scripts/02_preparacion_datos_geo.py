"""
02_preparacion_datos_geo.py - Enriquecimiento y Preparación de Datos Geográficos
Sistema General de Regalías - Instrucciones de Abono a Cuenta (IAC)

Objetivo:
- Integrar códigos DIVIPOLA completos
- Añadir clasificación regional SGR
- Preparar GeoJSON para mapas interactivos
- Generar datasets agregados por nivel territorial
- Calcular indicadores adicionales para visualización

Autor: Análisis SGR-IAC
Fecha: Mayo 2026
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
from datetime import datetime

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
GEO_DIR = DATA_DIR / "geo"
GEO_DIR.mkdir(exist_ok=True)
PROCESSED_DIR = DATA_DIR / "processed"

# Archivos de entrada
DF_FONDOS_FILE = PROCESSED_DIR / "iac_fondos_completo.csv"
GEOJSON_DEPTOS = BASE_DIR / "departamentos.geojson"
GEOJSON_MUNICIPIOS = BASE_DIR / "municipios.geojson"
GEOJSON_REGIONES = BASE_DIR / "regiones.geojson"

# ============================================================================
# MAPEOS Y CONFIGURACIONES
# ============================================================================

# Clasificación regional según SGR
REGIONES_SGR = {
    'Caribe': ['08', '13', '20', '23', '44', '47', '70'],  # Atlántico, Bolívar, Cesar, Córdoba, La Guajira, Magdalena, Sucre
    'Pacífico': ['27', '19', '52', '76'],  # Chocó, Cauca, Nariño, Valle
    'Andina': ['05', '15', '17', '18', '25', '41', '50', '54', '63', '66', '68', '73'],  # Antioquia, Boyacá, Caldas, Caquetá, Cundinamarca, Huila, Meta, N.Santander, Quindío, Risaralda, Santander, Tolima
    'Orinoquía': ['81', '85', '99'],  # Arauca, Casanare, Vichada
    'Amazonía': ['91', '86', '94', '95', '97'],  # Amazonas, Putumayo, Guainía, Guaviare, Vaupés
    'Insular': ['88'],  # San Andrés y Providencia
}

# Nombres completos de departamentos (normalización)
NOMBRES_DEPTOS = {
    '05': 'Antioquia', '08': 'Atlántico', '11': 'Bogotá D.C.', '13': 'Bolívar',
    '15': 'Boyacá', '17': 'Caldas', '18': 'Caquetá', '19': 'Cauca',
    '20': 'Cesar', '23': 'Córdoba', '25': 'Cundinamarca', '27': 'Chocó',
    '41': 'Huila', '44': 'La Guajira', '47': 'Magdalena', '50': 'Meta',
    '52': 'Nariño', '54': 'Norte de Santander', '63': 'Quindío', '66': 'Risaralda',
    '68': 'Santander', '70': 'Sucre', '73': 'Tolima', '76': 'Valle del Cauca',
    '81': 'Arauca', '85': 'Casanare', '86': 'Putumayo', '88': 'San Andrés',
    '91': 'Amazonas', '94': 'Guainía', '95': 'Guaviare', '97': 'Vaupés',
    '99': 'Vichada'
}

# Categorización de fondos (mejorada del EDA)
CATEGORIAS_FONDOS = {
    'Inversión': [
        'Asignaciones Directas (20% del SGR)',
        'Asignaciones directas anticipadas (5% del SGR)',
        'A. Local municipios',
        'Asignación para la Inversión Local - Ambiente y Desarrollo Sostenible',
        'Pueblos y Comunidades Indígenas',
        'Pueblos y Comunidades Indígenas - Ambiente y Desarrollo Sostenible',
        'Comunidades NARP',
        'Comunidades NARP - Ambiente y Desarrollo Sostenible',
        'Pueblo Rrom o Gitano',
        'Pueblo Rrom o Gitano - Ambiente y Desarrollo Sostenible',
        'Asignación para la Inversión Regional - Departamentos',
        'Asignación para la Inversión Regional - Regiones',
        'A. Ambiental',
        'A. Ciencia',
        'A. Ciencia ambiente',
        'Asignación Paz',
        'Cormagdalena'
    ],
    'Ahorro': [
        'Fondo de Ahorro y Estabilización (FAE)',
        'Fondo Nacional de Pensiones de las Entidades Territoriales (FONPET)'
    ],
    'Otros': [
        'Funcionamiento, operatividad y administración del sistema y evaluación y monitoreo del licenciamiento ambiental a los proyectos de exploración y explotación',
        'Fiscalización',
        'Sistema de Seguimiento,  Evaluación y Control (SSEC)'
    ],
    'No Aforados': [
        'Asignaciones Directas (20% del SGR) - No Aforados',
        'Asignaciones Directas Anticipadas (5% del SGR) - No Aforados'
    ]
}

# ============================================================================
# FUNCIONES DE PROCESAMIENTO
# ============================================================================

def cargar_datos():
    """Carga los datos procesados del EDA"""
    print(">> Cargando datos procesados...")
    df = pd.read_csv(DF_FONDOS_FILE, dtype={'Cod. Depto': str, 'Cod. Entidad': str})
    print(f"   [OK] {len(df):,} registros cargados")
    return df

def normalizar_codigo_divipola(codigo):
    """Normaliza códigos DIVIPOLA a 5 dígitos"""
    if pd.isna(codigo):
        return None

    codigo_str = str(codigo).strip()

    # Si no es numérico, retornar como está (entidades especiales)
    if not codigo_str.replace('0', '').replace('1', '').replace('2', '').replace('3', '').replace('4', '').replace('5', '').replace('6', '').replace('7', '').replace('8', '').replace('9', '').isdigit():
        return codigo_str

    # Remover decimales si existen
    if '.' in codigo_str:
        codigo_str = codigo_str.split('.')[0]

    # Rellenar con ceros a la izquierda hasta 5 dígitos
    return codigo_str.zfill(5)

def clasificar_tipo_entidad(codigo):
    """Clasifica el tipo de entidad según su código"""
    if pd.isna(codigo):
        return 'Desconocido'

    codigo_str = str(codigo).strip()

    # Entidades especiales (códigos no numéricos)
    if not codigo_str.isdigit():
        if codigo_str.startswith('RE'):
            return 'Región'
        elif codigo_str.startswith('CI'):
            return 'Comunidad Étnica'
        elif codigo_str.startswith('SE'):
            return 'Asignación Nacional'
        elif codigo_str.startswith('C0'):
            return 'Corporación Autónoma'
        elif codigo_str.startswith('FU'):
            return 'Funcionamiento SGR'
        elif codigo_str.startswith('FI'):
            return 'Fiscalización'
        elif codigo_str.startswith('MO'):
            return 'SSEC'
        else:
            return 'Especial'

    # Departamento (código termina en 000)
    if codigo_str.endswith('000'):
        return 'Departamento'

    # Bogotá
    if codigo_str == '11001':
        return 'Distrito Capital'

    # Municipio
    return 'Municipio'

def asignar_region_sgr(cod_depto):
    """Asigna la región SGR según el código de departamento"""
    if pd.isna(cod_depto):
        return 'Sin Región'

    # Extraer los dos primeros dígitos del código
    cod_depto_str = str(cod_depto).zfill(5)[:2]

    for region, deptos in REGIONES_SGR.items():
        if cod_depto_str in deptos:
            return region

    return 'Sin Región'

def enriquecer_dataframe(df):
    """Enriquece el DataFrame con información geográfica y clasificaciones"""
    print("\n>> Enriqueciendo datos...")

    # 1. Normalizar códigos
    print("   [1/6] Normalizando códigos DIVIPOLA...")
    df['Cod_Depto_Norm'] = df['Cod. Depto'].apply(normalizar_codigo_divipola)
    df['Cod_Entidad_Norm'] = df['Cod. Entidad'].apply(normalizar_codigo_divipola)

    # 2. Clasificar tipo de entidad
    print("   [2/6] Clasificando tipos de entidad...")
    df['Tipo_Entidad'] = df['Cod_Entidad_Norm'].apply(clasificar_tipo_entidad)

    # 3. Asignar región SGR
    print("   [3/6] Asignando regiones SGR...")
    df['Region_SGR'] = df['Cod_Depto_Norm'].apply(asignar_region_sgr)

    # 4. Calcular totales por categoría
    print("   [4/6] Calculando totales por categoría...")
    for categoria, fondos in CATEGORIAS_FONDOS.items():
        # Buscar columnas que coincidan con los fondos de esta categoría
        cols_categoria = []
        for fondo in fondos:
            # Buscar coincidencias parciales (por problemas de encoding)
            for col in df.columns:
                if fondo.lower() in col.lower() or col.lower() in fondo.lower():
                    if col not in ['Cod. Depto', 'Departamento', 'Cod. Entidad', 'Entidad', 'Total']:
                        cols_categoria.append(col)

        # Eliminar duplicados
        cols_categoria = list(set(cols_categoria))

        # Sumar columnas de la categoría
        if cols_categoria:
            df[f'Total_{categoria.replace(" ", "_")}'] = df[cols_categoria].sum(axis=1)
        else:
            df[f'Total_{categoria.replace(" ", "_")}'] = 0

    # 5. Calcular indicadores adicionales
    print("   [5/6] Calculando indicadores...")

    # Número de fondos con recursos > 0 por entidad
    cols_fondos = [col for col in df.columns if col not in
                   ['Cod. Depto', 'Departamento', 'Cod. Entidad', 'Entidad', 'Total'] and
                   df[col].dtype in ['int64', 'float64'] and not col.startswith('Total_')]

    df['Num_Fondos_Activos'] = (df[cols_fondos] > 0).sum(axis=1)

    # Índice de concentración (Herfindahl) por entidad
    # Calcula qué tan concentrados están los recursos en pocos fondos
    def calcular_herfindahl(row):
        valores = row[cols_fondos].values
        total = valores.sum()
        if total == 0:
            return 0
        proporciones = valores / total
        return (proporciones ** 2).sum()

    df['Indice_Concentracion'] = df.apply(calcular_herfindahl, axis=1)

    # 6. Indicadores adicionales
    print("   [6/6] Calculando porcentajes de participación...")
    df['Pct_Total'] = (df['Total'] / df['Total'].sum()) * 100

    print(f"   [OK] DataFrame enriquecido: {len(df.columns)} columnas")

    return df

def crear_agregacion_departamental(df):
    """Crea agregación de datos por departamento"""
    print("\n>> Creando agregación departamental...")

    # Filtrar solo entidades municipales y departamentales (excluir especiales)
    df_territoriales = df[df['Tipo_Entidad'].isin(['Municipio', 'Departamento', 'Distrito Capital'])].copy()

    # Columnas a agregar
    cols_to_sum = ['Total'] + [col for col in df.columns if col.startswith('Total_')]
    cols_to_sum = [col for col in cols_to_sum if col in df_territoriales.columns]

    # Agrupar por departamento
    agg_dict = {col: 'sum' for col in cols_to_sum}
    agg_dict['Tipo_Entidad'] = 'count'  # Contar entidades

    df_dept = df_territoriales.groupby(['Cod_Depto_Norm', 'Departamento', 'Region_SGR']).agg(agg_dict).reset_index()
    df_dept.rename(columns={'Tipo_Entidad': 'Num_Entidades'}, inplace=True)

    # Calcular participación
    df_dept['Pct_Total'] = (df_dept['Total'] / df_dept['Total'].sum()) * 100

    # Ordenar por total descendente
    df_dept = df_dept.sort_values('Total', ascending=False)

    print(f"   [OK] {len(df_dept)} departamentos agregados")

    return df_dept

def crear_agregacion_regional(df):
    """Crea agregación de datos por región SGR"""
    print("\n>> Creando agregación regional...")

    # Filtrar solo entidades territoriales
    df_territoriales = df[df['Tipo_Entidad'].isin(['Municipio', 'Departamento', 'Distrito Capital'])].copy()

    # Columnas a agregar
    cols_to_sum = ['Total'] + [col for col in df.columns if col.startswith('Total_')]
    cols_to_sum = [col for col in cols_to_sum if col in df_territoriales.columns]

    # Agrupar por región
    agg_dict = {col: 'sum' for col in cols_to_sum}
    agg_dict['Tipo_Entidad'] = 'count'

    df_region = df_territoriales.groupby('Region_SGR').agg(agg_dict).reset_index()
    df_region.rename(columns={'Tipo_Entidad': 'Num_Entidades'}, inplace=True)

    # Calcular participación
    df_region['Pct_Total'] = (df_region['Total'] / df_region['Total'].sum()) * 100

    # Ordenar por total descendente
    df_region = df_region.sort_values('Total', ascending=False)

    print(f"   [OK] {len(df_region)} regiones agregadas")

    return df_region

def enriquecer_geojson_departamentos(df_dept):
    """Enriquece el GeoJSON de departamentos con datos SGR"""
    print("\n>> Enriqueciendo GeoJSON de departamentos...")

    # Cargar GeoJSON
    with open(GEOJSON_DEPTOS, 'r', encoding='utf-8') as f:
        geojson = json.load(f)

    print(f"   [*] GeoJSON original: {len(geojson['features'])} features")

    # Crear diccionario de datos por código de departamento
    # Usar los primeros 2 dígitos del código normalizado para match
    datos_dict = {}
    for _, row in df_dept.iterrows():
        cod_completo = str(row['Cod_Depto_Norm']).zfill(5)
        cod_2dig = cod_completo[:2]  # Primeros 2 dígitos
        datos_dict[cod_2dig] = row.to_dict()
        datos_dict[cod_completo] = row.to_dict()  # También guardar código completo

    # Enriquecer features
    features_enriquecidas = []
    for feature in geojson['features']:
        # Intentar obtener código del departamento del GeoJSON
        # Puede estar en diferentes propiedades
        cod_dept = None
        props = feature.get('properties', {})

        # Buscar código en diferentes propiedades posibles (case-insensitive)
        for key in ['dpto_ccdgo', 'DPTO_CCDGO', 'COD_DPTO', 'cod_dpto', 'CODIGO', 'codigo', 'DPTO', 'dpto']:
            if key in props and props[key]:
                cod_dept = str(props[key])  # Mantener formato original (2 dígitos)
                break

        # Si se encuentra el código y tiene datos
        if cod_dept and cod_dept in datos_dict:
            # Agregar datos a las propiedades
            datos = datos_dict[cod_dept]
            for key, value in datos.items():
                # Convertir valores numéricos a tipos JSON válidos
                if isinstance(value, (np.integer, np.floating)):
                    value = float(value) if not pd.isna(value) else None
                feature['properties'][key] = value

            features_enriquecidas.append(feature)

    # Crear nuevo GeoJSON
    geojson_enriquecido = {
        'type': 'FeatureCollection',
        'features': features_enriquecidas
    }

    # Guardar
    output_file = GEO_DIR / 'departamentos_sgr.geojson'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(geojson_enriquecido, f, ensure_ascii=False, indent=2)

    print(f"   [OK] GeoJSON enriquecido: {len(features_enriquecidas)} departamentos")
    print(f"   [OK] Guardado en: {output_file}")

    return output_file

def enriquecer_geojson_municipios(df):
    """Enriquece el GeoJSON de municipios con datos SGR"""
    print("\n>> Enriqueciendo GeoJSON de municipios...")

    # Cargar GeoJSON
    with open(GEOJSON_MUNICIPIOS, 'r', encoding='utf-8') as f:
        geojson = json.load(f)

    print(f"   [*] GeoJSON original: {len(geojson['features'])} features")

    # Filtrar solo municipios
    df_municipios = df[df['Tipo_Entidad'].isin(['Municipio', 'Distrito Capital'])].copy()

    # Crear diccionario de datos por código de municipio
    datos_dict = {}
    for _, row in df_municipios.iterrows():
        cod = row['Cod_Entidad_Norm']
        datos_dict[cod] = row.to_dict()

    # Enriquecer features
    features_enriquecidas = []
    for feature in geojson['features']:
        cod_mpio = None
        props = feature.get('properties', {})

        # Buscar código en diferentes propiedades posibles (case-insensitive)
        for key in ['mpio_cdpmp', 'MPIO_CDPMP', 'COD_MPIO', 'cod_mpio', 'CODIGO', 'codigo', 'MPIO', 'mpio']:
            if key in props and props[key]:
                cod_mpio = str(props[key]).zfill(5)
                break

        # Si se encuentra el código y tiene datos
        if cod_mpio and cod_mpio in datos_dict:
            datos = datos_dict[cod_mpio]
            for key, value in datos.items():
                if isinstance(value, (np.integer, np.floating)):
                    value = float(value) if not pd.isna(value) else None
                feature['properties'][key] = value

            features_enriquecidas.append(feature)

    # Crear nuevo GeoJSON
    geojson_enriquecido = {
        'type': 'FeatureCollection',
        'features': features_enriquecidas
    }

    # Guardar
    output_file = GEO_DIR / 'municipios_sgr.geojson'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(geojson_enriquecido, f, ensure_ascii=False, indent=2)

    print(f"   [OK] GeoJSON enriquecido: {len(features_enriquecidas)} municipios")
    print(f"   [OK] Guardado en: {output_file}")

    return output_file

def crear_metadata_fondos():
    """Crea archivo de metadata de fondos para el dashboard"""
    print("\n>> Creando metadata de fondos...")

    fondos_metadata = []

    for categoria, fondos in CATEGORIAS_FONDOS.items():
        for fondo in fondos:
            fondos_metadata.append({
                'nombre': fondo,
                'categoria': categoria,
                'codigo': fondo.replace(' ', '_').replace('(', '').replace(')', '').replace('%', 'pct')
            })

    df_metadata = pd.DataFrame(fondos_metadata)

    # Guardar
    output_file = PROCESSED_DIR / 'fondos_metadata.csv'
    df_metadata.to_csv(output_file, index=False, encoding='utf-8-sig')

    print(f"   [OK] {len(df_metadata)} fondos documentados")
    print(f"   [OK] Guardado en: {output_file}")

    return df_metadata

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal"""

    print("\n" + "="*80)
    print("PREPARACIÓN Y ENRIQUECIMIENTO DE DATOS GEOGRÁFICOS - SGR IAC")
    print("="*80 + "\n")

    # 1. Cargar datos
    df = cargar_datos()

    # 2. Enriquecer DataFrame
    df_enriquecido = enriquecer_dataframe(df)

    # 3. Crear agregaciones
    df_dept = crear_agregacion_departamental(df_enriquecido)
    df_region = crear_agregacion_regional(df_enriquecido)

    # 4. Enriquecer GeoJSON
    if GEOJSON_DEPTOS.exists():
        enriquecer_geojson_departamentos(df_dept)
    else:
        print(f"   [!] GeoJSON de departamentos no encontrado: {GEOJSON_DEPTOS}")

    if GEOJSON_MUNICIPIOS.exists():
        enriquecer_geojson_municipios(df_enriquecido)
    else:
        print(f"   [!] GeoJSON de municipios no encontrado: {GEOJSON_MUNICIPIOS}")

    # 5. Crear metadata
    crear_metadata_fondos()

    # 6. Guardar DataFrames enriquecidos
    print("\n>> Guardando datasets procesados...")

    # DataFrame completo enriquecido
    output_completo = PROCESSED_DIR / 'iac_enriquecido.csv'
    df_enriquecido.to_csv(output_completo, index=False, encoding='utf-8-sig')
    print(f"   [OK] {output_completo}")

    # Agregación departamental
    output_dept = PROCESSED_DIR / 'iac_departamental.csv'
    df_dept.to_csv(output_dept, index=False, encoding='utf-8-sig')
    print(f"   [OK] {output_dept}")

    # Agregación regional
    output_region = PROCESSED_DIR / 'iac_regional.csv'
    df_region.to_csv(output_region, index=False, encoding='utf-8-sig')
    print(f"   [OK] {output_region}")

    # Top N entidades
    for n in [10, 20, 50]:
        top_n = df_enriquecido.nlargest(n, 'Total')
        output_top = PROCESSED_DIR / f'iac_top{n}.csv'
        top_n.to_csv(output_top, index=False, encoding='utf-8-sig')
        print(f"   [OK] {output_top}")

    # Resumen final
    print("\n" + "="*80)
    print("[OK] PREPARACIÓN COMPLETADA")
    print("="*80)
    print(f"\n[*] Datasets generados:")
    print(f"    - Completo enriquecido: {len(df_enriquecido):,} registros")
    print(f"    - Departamental: {len(df_dept):,} departamentos")
    print(f"    - Regional: {len(df_region):,} regiones")
    print(f"    - Top 10, 20, 50 entidades")
    print(f"\n[*] GeoJSON enriquecidos en: {GEO_DIR}")
    print(f"[*] Datasets procesados en: {PROCESSED_DIR}")
    print("\n")

if __name__ == "__main__":
    main()
