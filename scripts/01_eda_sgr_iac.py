"""
01_eda_sgr_iac.py - Análisis Exploratorio de Datos (EDA)
Sistema General de Regalías - Instrucciones de Abono a Cuenta (IAC)

Objetivo:
- Explorar estructura y calidad de datos del Excel
- Generar estadísticas descriptivas completas
- Identificar patrones, outliers y problemas de datos
- Validar códigos DIVIPOLA y estructura territorial

Autor: Análisis SGR-IAC
Fecha: Mayo 2026
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

# Rutas
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
(DATA_DIR / "processed").mkdir(exist_ok=True)

EXCEL_FILE = BASE_DIR / "IAC Detalle por Fondos.xlsx"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)
(OUTPUT_DIR / "eda").mkdir(exist_ok=True)

# Archivo de salida del reporte
REPORT_FILE = OUTPUT_DIR / "eda" / f"reporte_eda_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

# ============================================================================
# CLASE PARA GENERAR REPORTES
# ============================================================================

class ReporteEDA:
    """Generador de reportes de análisis exploratorio"""

    def __init__(self, archivo_salida):
        self.archivo = archivo_salida
        self.lineas = []

    def agregar(self, texto, nivel=0):
        """Agrega una línea al reporte con indentación"""
        indent = "  " * nivel
        self.lineas.append(f"{indent}{texto}")

    def agregar_seccion(self, titulo):
        """Agrega una sección con separadores"""
        separador = "=" * 80
        self.lineas.append(f"\n{separador}")
        self.lineas.append(f"{titulo}")
        self.lineas.append(separador)

    def agregar_subseccion(self, titulo):
        """Agrega una subsección"""
        self.lineas.append(f"\n{'-' * 80}")
        self.lineas.append(f"{titulo}")
        self.lineas.append("-" * 80)

    def guardar(self):
        """Guarda el reporte en archivo"""
        with open(self.archivo, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.lineas))
        print(f"\n[OK] Reporte guardado en: {self.archivo}")

    def imprimir(self):
        """Imprime el reporte en consola"""
        print('\n'.join(self.lineas))

# ============================================================================
# FUNCIONES DE ANÁLISIS
# ============================================================================

def cargar_datos_excel():
    """Carga las hojas del archivo Excel"""
    print(">> Cargando datos del Excel...")

    # Cargar todas las hojas
    excel_file = pd.ExcelFile(EXCEL_FILE)
    print(f"   Hojas encontradas: {excel_file.sheet_names}")

    # Cargar hoja principal
    df_fondos = pd.read_excel(EXCEL_FILE, sheet_name='IAC Fondos')
    print(f"   [OK] 'IAC Fondos' cargada: {df_fondos.shape[0]} filas x {df_fondos.shape[1]} columnas")

    # Cargar hoja de asignaciones directas si existe
    df_directas = None
    if 'IAC Directas' in excel_file.sheet_names:
        df_directas = pd.read_excel(EXCEL_FILE, sheet_name='IAC Directas')
        print(f"   [OK] 'IAC Directas' cargada: {df_directas.shape[0]} filas x {df_directas.shape[1]} columnas")

    return df_fondos, df_directas

def analizar_estructura_basica(df, reporte, nombre_hoja="IAC Fondos"):
    """Analiza estructura básica del DataFrame"""
    reporte.agregar_seccion(f"1. ESTRUCTURA BÁSICA - {nombre_hoja}")

    reporte.agregar(f"Dimensiones: {df.shape[0]:,} filas × {df.shape[1]:,} columnas")
    reporte.agregar(f"Memoria utilizada: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    reporte.agregar_subseccion("1.1 Columnas y Tipos de Datos")
    for col in df.columns:
        dtype = df[col].dtype
        non_null = df[col].notna().sum()
        null_pct = (df[col].isna().sum() / len(df)) * 100
        reporte.agregar(f"  • {col}")
        reporte.agregar(f"    - Tipo: {dtype}", 1)
        reporte.agregar(f"    - No nulos: {non_null:,} ({100-null_pct:.1f}%)", 1)
        if null_pct > 0:
            reporte.agregar(f"    - Nulos: {df[col].isna().sum():,} ({null_pct:.1f}%)", 1)

    reporte.agregar_subseccion("1.2 Primeras 5 filas (muestra)")
    reporte.agregar(str(df.head()))

def analizar_columnas_territoriales(df, reporte):
    """Analiza las columnas de códigos y nombres territoriales"""
    reporte.agregar_seccion("2. ANÁLISIS TERRITORIAL")

    # Códigos de departamento
    reporte.agregar_subseccion("2.1 Códigos de Departamento")
    deptos_unicos = df['Cod. Depto'].nunique()
    reporte.agregar(f"Departamentos únicos: {deptos_unicos}")

    # Listar todos los departamentos
    dept_counts = df.groupby(['Cod. Depto', 'Departamento']).size().reset_index(name='num_registros')
    dept_counts = dept_counts.sort_values('num_registros', ascending=False)
    reporte.agregar("\nDepartamentos en los datos:")
    for _, row in dept_counts.iterrows():
        reporte.agregar(f"  {row['Cod. Depto']:5} - {row['Departamento']:30} ({row['num_registros']:4} registros)")

    # Códigos de entidad
    reporte.agregar_subseccion("2.2 Códigos de Entidad")
    entidades_unicas = df['Cod. Entidad'].nunique()
    reporte.agregar(f"Entidades únicas: {entidades_unicas:,}")

    # Clasificar tipos de entidad por patrón de código
    reporte.agregar("\nClasificación por tipo de código:")

    # Entidades departamentales (código termina en 000)
    deptos_directos = df[df['Cod. Entidad'].astype(str).str.endswith('000')]
    reporte.agregar(f"  • Departamentos (códigos *000): {len(deptos_directos):,} registros")

    # Municipios (código no termina en 000 y es numérico)
    municipios = df[~df['Cod. Entidad'].astype(str).str.endswith('000') &
                     df['Cod. Entidad'].apply(lambda x: str(x).isdigit() if pd.notna(x) else False)]
    reporte.agregar(f"  • Municipios (códigos numéricos): {len(municipios):,} registros")

    # Entidades especiales (códigos no numéricos o patrones especiales)
    especiales = df[~df['Cod. Entidad'].apply(lambda x: str(x).isdigit() if pd.notna(x) else False)]
    reporte.agregar(f"  • Entidades especiales (no numéricos): {len(especiales):,} registros")

    if len(especiales) > 0:
        reporte.agregar("\n  Ejemplos de entidades especiales:")
        for _, row in especiales[['Cod. Entidad', 'Entidad']].drop_duplicates().head(10).iterrows():
            reporte.agregar(f"    - {row['Cod. Entidad']}: {row['Entidad']}")

def analizar_fondos(df, reporte):
    """Analiza las columnas de fondos (recursos)"""
    reporte.agregar_seccion("3. ANÁLISIS DE FONDOS")

    # Identificar columnas de fondos (numéricas, excluyendo códigos)
    cols_fondos = [col for col in df.columns if col not in
                   ['Cod. Depto', 'Departamento', 'Cod. Entidad', 'Entidad'] and
                   df[col].dtype in ['int64', 'float64']]

    reporte.agregar(f"Número de fondos identificados: {len(cols_fondos)}")
    reporte.agregar(f"Columna de total: {'Total' in df.columns}")

    # Categorización de fondos según el prompt
    categorias_fondos = {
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

    # Análisis por cada fondo
    reporte.agregar_subseccion("3.1 Estadísticas por Fondo")

    fondos_stats = []
    for col in cols_fondos:
        if col != 'Total':
            # Estadísticas básicas
            total = df[col].sum()
            count = (df[col] > 0).sum()
            mean = df[col].mean()
            median = df[col].median()
            std = df[col].std()
            min_val = df[col].min()
            max_val = df[col].max()

            # Identificar categoría
            categoria = 'Sin categorizar'
            for cat, fondos_cat in categorias_fondos.items():
                # Buscar coincidencia parcial (por encoding)
                for fondo_cat in fondos_cat:
                    if fondo_cat.lower() in col.lower() or col.lower() in fondo_cat.lower():
                        categoria = cat
                        break
                if categoria != 'Sin categorizar':
                    break

            fondos_stats.append({
                'Fondo': col,
                'Categoría': categoria,
                'Total (M COP)': total,
                'Entidades': count,
                'Media': mean,
                'Mediana': median,
                'Desv. Est.': std,
                'Mínimo': min_val,
                'Máximo': max_val
            })

    # Ordenar por total descendente
    df_fondos_stats = pd.DataFrame(fondos_stats).sort_values('Total (M COP)', ascending=False)

    # Convertir a miles de millones para reporte
    for _, row in df_fondos_stats.iterrows():
        total_mmm = row['Total (M COP)'] / 1_000_000
        entidades = int(row['Entidades'])
        categoria = row['Categoría']
        reporte.agregar(f"\n📊 {row['Fondo']}")
        reporte.agregar(f"   Categoría: {categoria}", 1)
        reporte.agregar(f"   Total: ${total_mmm:,.2f} MMM COP", 1)
        reporte.agregar(f"   Entidades beneficiadas: {entidades:,}", 1)
        if entidades > 0:
            promedio_mmm = (row['Media'] / 1_000_000)
            reporte.agregar(f"   Promedio por entidad: ${promedio_mmm:,.2f} M COP", 1)
            reporte.agregar(f"   Mediana: ${row['Mediana']:,.0f} COP", 1)
            reporte.agregar(f"   Rango: ${row['Mínimo']:,.0f} - ${row['Máximo']:,.0f} COP", 1)

    # Resumen por categoría
    reporte.agregar_subseccion("3.2 Resumen por Categoría")
    df_fondos_stats['Total_MMM'] = df_fondos_stats['Total (M COP)'] / 1_000_000
    resumen_cat = df_fondos_stats.groupby('Categoría').agg({
        'Total_MMM': 'sum',
        'Fondo': 'count'
    }).reset_index()
    resumen_cat.columns = ['Categoría', 'Total (MMM COP)', 'Num. Fondos']
    resumen_cat = resumen_cat.sort_values('Total (MMM COP)', ascending=False)

    total_general = resumen_cat['Total (MMM COP)'].sum()
    for _, row in resumen_cat.iterrows():
        pct = (row['Total (MMM COP)'] / total_general) * 100
        reporte.agregar(f"{row['Categoría']:20} - ${row['Total (MMM COP)']:10,.2f} MMM ({pct:5.1f}%) - {int(row['Num. Fondos']):2} fondos")

    reporte.agregar(f"\n{'TOTAL':20} - ${total_general:10,.2f} MMM COP")

    return df_fondos_stats, resumen_cat

def analizar_calidad_datos(df, reporte):
    """Analiza calidad y consistencia de datos"""
    reporte.agregar_seccion("4. CALIDAD DE DATOS")

    # Valores nulos
    reporte.agregar_subseccion("4.1 Valores Nulos")
    nulos = df.isnull().sum()
    if nulos.sum() == 0:
        reporte.agregar("[OK] No se encontraron valores nulos")
    else:
        cols_con_nulos = nulos[nulos > 0]
        for col, count in cols_con_nulos.items():
            pct = (count / len(df)) * 100
            reporte.agregar(f"  [!] {col}: {count:,} nulos ({pct:.1f}%)")

    # Duplicados
    reporte.agregar_subseccion("4.2 Duplicados")
    duplicados = df.duplicated(subset=['Cod. Entidad']).sum()
    if duplicados == 0:
        reporte.agregar("[OK] No se encontraron códigos de entidad duplicados")
    else:
        reporte.agregar(f"[!] {duplicados:,} códigos de entidad duplicados")
        # Mostrar ejemplos
        dups = df[df.duplicated(subset=['Cod. Entidad'], keep=False)].sort_values('Cod. Entidad')
        reporte.agregar("\nEjemplos de duplicados:")
        for cod in dups['Cod. Entidad'].unique()[:5]:
            reporte.agregar(f"  Código {cod}:")
            for _, row in dups[dups['Cod. Entidad'] == cod][['Entidad']].iterrows():
                reporte.agregar(f"    - {row['Entidad']}", 1)

    # Validación de totales
    reporte.agregar_subseccion("4.3 Validación de Totales")
    if 'Total' in df.columns:
        # Calcular total sumando todas las columnas de fondos
        cols_fondos = [col for col in df.columns if col not in
                       ['Cod. Depto', 'Departamento', 'Cod. Entidad', 'Entidad', 'Total'] and
                       df[col].dtype in ['int64', 'float64']]

        df['Total_Calculado'] = df[cols_fondos].sum(axis=1)
        df['Diferencia'] = df['Total'] - df['Total_Calculado']

        # Tolerancia de 1 peso por errores de redondeo
        inconsistencias = (df['Diferencia'].abs() > 1).sum()

        if inconsistencias == 0:
            reporte.agregar("[OK] Columna 'Total' es consistente con la suma de fondos")
        else:
            reporte.agregar(f"[!] {inconsistencias:,} registros con diferencias en Total")
            max_diff = df['Diferencia'].abs().max()
            reporte.agregar(f"   Diferencia máxima: ${max_diff:,.0f} COP")
            # Mostrar ejemplos
            ejemplos = df[df['Diferencia'].abs() > 1].nlargest(5, 'Diferencia')[
                ['Entidad', 'Total', 'Total_Calculado', 'Diferencia']
            ]
            reporte.agregar("\n   Top 5 diferencias:")
            for _, row in ejemplos.iterrows():
                reporte.agregar(f"     {row['Entidad']}: Registrado=${row['Total']:,.0f}, Calculado=${row['Total_Calculado']:,.0f}, Diff=${row['Diferencia']:,.0f}")

def analizar_concentracion(df, reporte):
    """Analiza concentración de recursos"""
    reporte.agregar_seccion("5. ANÁLISIS DE CONCENTRACIÓN")

    if 'Total' not in df.columns:
        reporte.agregar("[!] No se puede realizar análisis de concentración sin columna 'Total'")
        return

    # Ordenar por total descendente
    df_sorted = df.sort_values('Total', ascending=False).copy()
    total_general = df_sorted['Total'].sum()

    # Top 10, 20, 50
    for n in [10, 20, 50]:
        if len(df_sorted) >= n:
            top_n = df_sorted.head(n)
            suma_top_n = top_n['Total'].sum()
            pct_top_n = (suma_top_n / total_general) * 100
            reporte.agregar(f"Top {n:2} entidades concentran: ${suma_top_n/1_000_000:,.2f} MMM ({pct_top_n:.2f}%)")

    # Top 10 detallado
    reporte.agregar_subseccion("5.1 Top 10 Entidades")
    for i, (_, row) in enumerate(df_sorted.head(10).iterrows(), 1):
        total_mmm = row['Total'] / 1_000_000
        pct = (row['Total'] / total_general) * 100
        reporte.agregar(f"{i:2}. {row['Entidad']:45} ${total_mmm:10,.2f} MMM ({pct:5.2f}%)")

    # Bottom 10
    reporte.agregar_subseccion("5.2 Bottom 10 Entidades")
    for i, (_, row) in enumerate(df_sorted.tail(10).iterrows(), 1):
        total_cop = row['Total']
        reporte.agregar(f"{i:2}. {row['Entidad']:45} ${total_cop:15,.0f} COP")

def analizar_distribucion_geografica(df, reporte):
    """Analiza distribución geográfica de recursos"""
    reporte.agregar_seccion("6. DISTRIBUCIÓN GEOGRÁFICA")

    # Agregación por departamento
    reporte.agregar_subseccion("6.1 Totales por Departamento")

    dept_totals = df.groupby(['Cod. Depto', 'Departamento'])['Total'].sum().reset_index()
    dept_totals = dept_totals.sort_values('Total', ascending=False)

    total_gral = dept_totals['Total'].sum()

    reporte.agregar(f"{'Código':8} {'Departamento':25} {'Total (MMM COP)':>15} {'%':>6}")
    reporte.agregar("-" * 60)
    for _, row in dept_totals.iterrows():
        total_mmm = row['Total'] / 1_000_000
        pct = (row['Total'] / total_gral) * 100
        reporte.agregar(f"{row['Cod. Depto']:8} {row['Departamento']:25} ${total_mmm:13,.2f} {pct:5.1f}%")

    # Conteo de entidades por departamento
    reporte.agregar_subseccion("6.2 Número de Entidades por Departamento")
    dept_counts = df.groupby(['Cod. Depto', 'Departamento']).size().reset_index(name='Num_Entidades')
    dept_counts = dept_counts.sort_values('Num_Entidades', ascending=False)

    for _, row in dept_counts.head(15).iterrows():
        reporte.agregar(f"{row['Departamento']:25} {row['Num_Entidades']:3} entidades")

def generar_estadisticas_generales(df, reporte):
    """Genera estadísticas generales del dataset"""
    reporte.agregar_seccion("7. ESTADÍSTICAS GENERALES")

    # Totales generales
    if 'Total' in df.columns:
        total_distribuido = df['Total'].sum()
        num_entidades = len(df)
        promedio = total_distribuido / num_entidades

        reporte.agregar(f"Total distribuido: ${total_distribuido/1_000_000:,.2f} MMM COP")
        reporte.agregar(f"Número de entidades: {num_entidades:,}")
        reporte.agregar(f"Promedio por entidad: ${promedio/1_000_000:,.2f} M COP")
        reporte.agregar(f"Mediana: ${df['Total'].median():,.0f} COP")
        reporte.agregar(f"Desviación estándar: ${df['Total'].std()/1_000_000:,.2f} M COP")

def identificar_problemas_y_recomendaciones(df, df_fondos_stats, reporte):
    """Identifica problemas potenciales y genera recomendaciones"""
    reporte.agregar_seccion("8. PROBLEMAS IDENTIFICADOS Y RECOMENDACIONES")

    problemas = []

    # 1. Encoding de columnas
    cols_con_encoding = [col for col in df.columns if '�' in col or 'Ã' in col]
    if cols_con_encoding:
        problemas.append({
            'tipo': 'ENCODING',
            'descripcion': f'Se detectaron {len(cols_con_encoding)} columnas con problemas de encoding',
            'detalles': cols_con_encoding[:5],
            'recomendacion': 'Corregir encoding al cargar Excel (encoding="utf-8" o "latin1")'
        })

    # 2. Fondos sin categorizar
    sin_cat = df_fondos_stats[df_fondos_stats['Categoría'] == 'Sin categorizar']
    if len(sin_cat) > 0:
        problemas.append({
            'tipo': 'CATEGORIZACIÓN',
            'descripcion': f'{len(sin_cat)} fondos no fueron categorizados',
            'detalles': sin_cat['Fondo'].tolist(),
            'recomendacion': 'Revisar y asignar categoría (Inversión, Ahorro, Otros, No Aforados)'
        })

    # 3. Entidades con código 0 o inválido
    codigos_invalidos = df[df['Cod. Entidad'].apply(lambda x: x == 0 or x == '0' if pd.notna(x) else False)]
    if len(codigos_invalidos) > 0:
        problemas.append({
            'tipo': 'CÓDIGOS DIVIPOLA',
            'descripcion': f'{len(codigos_invalidos)} entidades con código inválido o 0',
            'detalles': codigos_invalidos['Entidad'].tolist()[:5],
            'recomendacion': 'Validar y corregir códigos DIVIPOLA'
        })

    # Mostrar problemas
    if problemas:
        for i, prob in enumerate(problemas, 1):
            reporte.agregar(f"\n[!] PROBLEMA {i}: {prob['tipo']}")
            reporte.agregar(f"   {prob['descripcion']}")
            if prob['detalles']:
                reporte.agregar(f"   Ejemplos: {prob['detalles']}")
            reporte.agregar(f"   [*] Recomendacion: {prob['recomendacion']}")
    else:
        reporte.agregar("[OK] No se identificaron problemas criticos en los datos")

    # Recomendaciones generales
    reporte.agregar_subseccion("8.1 Recomendaciones para el Dashboard")
    recomendaciones = [
        "1. Usar escala logarítmica en mapas municipales (gran variación de valores)",
        "2. Crear filtros por categoría de fondo (Inversión, Ahorro, Otros, No Aforados)",
        "3. Implementar tooltips detallados en mapas con desglose de fondos principales",
        "4. Generar mapas departamentales individuales para visualización de municipios",
        "5. Incluir análisis de recursos per cápita (requiere integrar datos poblacionales)",
        "6. Crear visualización de flujo (Sankey) entre categorías, fondos y entidades",
        "7. Implementar comparador de entidades similar (benchmarking)",
        "8. Generar indicador de diversificación de fondos por entidad"
    ]

    for rec in recomendaciones:
        reporte.agregar(rec)

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal del análisis exploratorio"""

    print("\n" + "="*80)
    print("ANÁLISIS EXPLORATORIO DE DATOS (EDA) - SGR IAC")
    print("="*80 + "\n")

    # Crear reporte
    reporte = ReporteEDA(REPORT_FILE)
    reporte.agregar("REPORTE DE ANÁLISIS EXPLORATORIO DE DATOS")
    reporte.agregar("Sistema General de Regalías - Instrucciones de Abono a Cuenta (IAC)")
    reporte.agregar(f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    reporte.agregar(f"Archivo analizado: {EXCEL_FILE}")

    # 1. Cargar datos
    df_fondos, df_directas = cargar_datos_excel()

    # 2. Análisis de la hoja principal
    analizar_estructura_basica(df_fondos, reporte, "IAC Fondos")
    analizar_columnas_territoriales(df_fondos, reporte)
    df_fondos_stats, resumen_cat = analizar_fondos(df_fondos, reporte)
    analizar_calidad_datos(df_fondos, reporte)
    analizar_concentracion(df_fondos, reporte)
    analizar_distribucion_geografica(df_fondos, reporte)
    generar_estadisticas_generales(df_fondos, reporte)
    identificar_problemas_y_recomendaciones(df_fondos, df_fondos_stats, reporte)

    # 3. Análisis de hoja de directas si existe
    if df_directas is not None:
        reporte.agregar_seccion("9. ANÁLISIS HOJA 'IAC DIRECTAS'")
        analizar_estructura_basica(df_directas, reporte, "IAC Directas")
        # Aquí se puede expandir con análisis específico de esta hoja

    # 4. Guardar reporte
    reporte.guardar()

    # 5. Guardar datos procesados
    print("\n>> Guardando datos procesados...")

    # Guardar CSV del DataFrame principal
    csv_file = DATA_DIR / "processed" / "iac_fondos_completo.csv"
    df_fondos.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"   [OK] {csv_file}")

    # Guardar estadísticas de fondos
    stats_file = DATA_DIR / "processed" / "fondos_estadisticas.csv"
    df_fondos_stats.to_csv(stats_file, index=False, encoding='utf-8-sig')
    print(f"   [OK] {stats_file}")

    # Guardar resumen por categoría
    cat_file = DATA_DIR / "processed" / "resumen_categorias.csv"
    resumen_cat.to_csv(cat_file, index=False, encoding='utf-8-sig')
    print(f"   [OK] {cat_file}")

    # Guardar agregación departamental
    dept_file = DATA_DIR / "processed" / "agregacion_departamental.csv"
    dept_agg = df_fondos.groupby(['Cod. Depto', 'Departamento'])['Total'].sum().reset_index()
    dept_agg = dept_agg.sort_values('Total', ascending=False)
    dept_agg.to_csv(dept_file, index=False, encoding='utf-8-sig')
    print(f"   [OK] {dept_file}")

    print("\n" + "="*80)
    print("[OK] ANALISIS COMPLETADO")
    print("="*80)
    print(f"\n[*] Reporte completo: {REPORT_FILE}")
    print(f"[*] Datos procesados: {DATA_DIR / 'processed'}")
    print("\n")

if __name__ == "__main__":
    main()
