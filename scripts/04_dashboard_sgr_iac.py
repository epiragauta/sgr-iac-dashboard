"""
04_dashboard_sgr_iac.py - Dashboard Web Interactivo
Sistema General de Regalías - Instrucciones de Abono a Cuenta (IAC)

Objetivo:
- Crear dashboard web interactivo con Plotly Dash
- Integrar todos los mapas y análisis generados
- Proporcionar filtros dinámicos y visualizaciones sincronizadas
- KPIs ejecutivos y análisis detallado

Autor: Análisis SGR-IAC
Fecha: Mayo 2026

Uso:
    python 04_dashboard_sgr_iac.py
    Luego abrir navegador en: http://127.0.0.1:8050
"""

import pandas as pd
import numpy as np
import json
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
from dash import Dash, html, dcc, Input, Output, callback
import dash_bootstrap_components as dbc

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
GEO_DIR = DATA_DIR / "geo"
PROCESSED_DIR = DATA_DIR / "processed"

# Archivos de datos
DF_ENRIQUECIDO = PROCESSED_DIR / "iac_enriquecido.csv"
DF_DEPARTAMENTAL = PROCESSED_DIR / "iac_departamental.csv"
DF_REGIONAL = PROCESSED_DIR / "iac_regional.csv"
DF_FONDOS_STATS = PROCESSED_DIR / "fondos_estadisticas.csv"
DF_METADATA = PROCESSED_DIR / "fondos_metadata.csv"

# GeoJSON
GEOJSON_DEPTOS = GEO_DIR / "departamentos_sgr.geojson"
GEOJSON_MUNICIPIOS = GEO_DIR / "municipios_sgr.geojson"

# ============================================================================
# CARGAR DATOS - OPTIMIZADO PARA INICIO RÁPIDO
# ============================================================================

print(">> Cargando datos esenciales para dashboard...")

# Cargar solo CSVs al inicio (rápido)
try:
    df_enriquecido = pd.read_csv(DF_ENRIQUECIDO, dtype={'Cod_Entidad_Norm': str, 'Cod_Depto_Norm': str})
    df_departamental = pd.read_csv(DF_DEPARTAMENTAL, dtype={'Cod_Depto_Norm': str})
    df_regional = pd.read_csv(DF_REGIONAL)
    df_fondos_stats = pd.read_csv(DF_FONDOS_STATS)

    # Preparar códigos de 2 dígitos para departamentos
    df_departamental['Cod_2dig'] = df_departamental['Cod_Depto_Norm'].astype(str).str.zfill(5).str[:2]

    print("   [OK] CSVs cargados")
except Exception as e:
    print(f"   [ERROR] No se pudieron cargar CSVs: {e}")
    raise

# Variables globales para GeoJSON (carga lazy)
geojson_deptos = None
geojson_municipios = None

def cargar_geojson_deptos():
    """Carga GeoJSON de departamentos bajo demanda"""
    global geojson_deptos
    if geojson_deptos is None:
        print("   [*] Cargando GeoJSON departamentos...")
        with open(GEOJSON_DEPTOS, 'r', encoding='utf-8') as f:
            geojson_deptos = json.load(f)
        print("   [OK] GeoJSON departamentos cargado")
    return geojson_deptos

def cargar_geojson_municipios():
    """Carga GeoJSON de municipios bajo demanda (24 MB - lento)"""
    global geojson_municipios
    if geojson_municipios is None:
        print("   [*] Cargando GeoJSON municipios (24 MB)...")
        with open(GEOJSON_MUNICIPIOS, 'r', encoding='utf-8') as f:
            geojson_municipios = json.load(f)
        print("   [OK] GeoJSON municipios cargado")
    return geojson_municipios

print("   [OK] Dashboard listo para iniciar")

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

def crear_kpi_card(titulo, valor, subtitulo="", color_key="turquesa"):
    """Crea una tarjeta de KPI estilo DNP 2026"""
    color = COLORS.get(color_key, COLORS['turquesa'])

    return html.Div([
        html.Div([
            html.Div(titulo, style={
                'fontSize': '9px',
                'fontWeight': '800',
                'letterSpacing': '0.09em',
                'textTransform': 'uppercase',
                'color': COLORS['gris_suave'],
                'marginBottom': '5px'
            }),
            html.Div(valor, style={
                'fontSize': '28px',
                'fontWeight': '900',
                'lineHeight': '1',
                'color': COLORS['gris_texto']
            }),
            html.Div(subtitulo, style={
                'fontSize': '10px',
                'color': COLORS['gris_suave'],
                'marginTop': '4px'
            })
        ], style={'padding': '16px 14px 12px', 'position': 'relative'}),
        html.Div(style={
            'position': 'absolute',
            'bottom': '0',
            'left': '0',
            'right': '0',
            'height': '3px',
            'background': color
        })
    ], style={
        'background': COLORS['fondo_warm'],
        'border': f"1px solid {COLORS['gris_claro']}",
        'borderRadius': '8px',
        'position': 'relative',
        'overflow': 'hidden'
    })

# ============================================================================
# PALETA DE COLORES DNP 2026 / BDC GOV.CO v5.0
# ============================================================================

COLORS = {
    'turquesa': '#00c3c1',    # Innovación y apertura
    'magenta': '#fe1b7b',     # Inclusión y transformación
    'amarillo': '#ffca00',    # Desarrollo y esperanza
    'naranja': '#fbb03b',     # Secundario
    'morado': '#7f47dd',      # Secundario
    'fondo_warm': '#f5f2e9',  # Fondo cálido
    'blanco': '#ffffff',
    'gris_texto': '#3d3d3d',
    'gris_medio': '#5e5e5e',
    'gris_suave': '#9b9b9b',
    'gris_claro': '#ebebeb'
}

# ============================================================================
# INICIALIZAR APP
# ============================================================================

app = Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    'https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;600;700;800;900&display=swap'
])
app.title = "Dashboard SGR-IAC · DNP"

# CSS personalizado DNP 2026
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            * {
                font-family: 'Nunito Sans', Arial, sans-serif !important;
            }

            body {
                background: ''' + COLORS['fondo_warm'] + ''' !important;
                color: ''' + COLORS['gris_texto'] + ''' !important;
            }

            .nav-pills .nav-link.active {
                background-color: ''' + COLORS['turquesa'] + ''' !important;
            }

            .nav-pills .nav-link {
                color: ''' + COLORS['gris_medio'] + ''' !important;
                font-weight: 700;
                font-size: 12px;
            }

            .nav-pills .nav-link:hover {
                color: ''' + COLORS['turquesa'] + ''' !important;
            }

            h1, h2, h3, h4, h5, h6 {
                color: ''' + COLORS['gris_texto'] + ''' !important;
                font-weight: 900 !important;
            }

            .card {
                border: none !important;
                box-shadow: 0 2px 14px rgba(0,0,0,.07) !important;
            }

            label {
                color: ''' + COLORS['gris_texto'] + ''' !important;
                font-weight: 700 !important;
                font-size: 11px !important;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            .Select-control {
                border-color: ''' + COLORS['gris_claro'] + ''' !important;
            }

            /* Tabs DNP style */
            .nav-tabs .nav-link {
                color: ''' + COLORS['gris_medio'] + ''' !important;
                font-weight: 700;
                border: none !important;
                border-bottom: 2px solid transparent !important;
            }

            .nav-tabs .nav-link.active {
                color: ''' + COLORS['turquesa'] + ''' !important;
                border-bottom: 2px solid ''' + COLORS['turquesa'] + ''' !important;
                background: transparent !important;
            }

            .nav-tabs {
                border-bottom: 2px solid ''' + COLORS['gris_claro'] + ''' !important;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# ============================================================================
# LAYOUT DEL DASHBOARD
# ============================================================================

app.layout = html.Div([

    # Franja tricolor diagonal (elemento principal de marca DNP)
    html.Div(style={
        'height': '6px',
        'background': f"linear-gradient(105deg, {COLORS['turquesa']} 0%, {COLORS['turquesa']} 31%, {COLORS['magenta']} 31%, {COLORS['magenta']} 63%, {COLORS['amarillo']} 63%, {COLORS['amarillo']} 100%)"
    }),

    # Navegación sticky
    html.Nav([
        html.Div([
            html.Div([
                html.Span("SGR", style={
                    'background': COLORS['turquesa'],
                    'color': '#fff',
                    'fontSize': '10px',
                    'fontWeight': '900',
                    'padding': '2px 8px',
                    'borderRadius': '4px',
                    'letterSpacing': '0.06em',
                    'marginRight': '8px'
                }),
                html.Span("Dashboard IAC", style={
                    'fontWeight': '800',
                    'fontSize': '14px',
                    'color': COLORS['gris_texto']
                })
            ], style={'display': 'flex', 'alignItems': 'center', 'marginRight': 'auto'}),
            html.Div("DNP · DPIP", style={
                'fontSize': '12px',
                'fontWeight': '700',
                'color': COLORS['gris_medio']
            })
        ], style={
            'display': 'flex',
            'alignItems': 'center',
            'gap': '24px',
            'maxWidth': '1400px',
            'margin': '0 auto',
            'padding': '0 32px',
            'height': '54px'
        })
    ], style={
        'position': 'sticky',
        'top': '0',
        'zIndex': '100',
        'background': COLORS['blanco'],
        'boxShadow': f"0 1px 0 {COLORS['gris_claro']}"
    }),

    # Contenido principal
    dbc.Container([

        # Hero section
        html.Div([
            html.Div("Análisis de Recursos", style={
                'fontSize': '10px',
                'fontWeight': '800',
                'letterSpacing': '0.12em',
                'textTransform': 'uppercase',
                'color': COLORS['turquesa'],
                'marginBottom': '18px',
                'marginTop': '40px'
            }),
            html.H1([
                "Sistema General de Regalías - ",
                html.Span("Instrucciones de Abono a Cuenta", style={'color': COLORS['magenta']})
            ], style={
                'fontSize': 'clamp(30px, 3.8vw, 50px)',
                'fontWeight': '900',
                'lineHeight': '1.06',
                'letterSpacing': '-0.02em',
                'marginBottom': '12px'
            }),
            html.P("Distribución de recursos del SGR por entidad territorial, fondo y categoría",
                   style={
                       'fontSize': '14px',
                       'color': COLORS['gris_medio'],
                       'maxWidth': '700px',
                       'lineHeight': '1.7',
                       'marginBottom': '36px'
                   })
        ]),

        # KPIs principales
        dbc.Row([
            dbc.Col([
                crear_kpi_card(
                    "Total Distribuido",
                    formatear_millones(df_enriquecido['Total'].sum()),
                    "Billones de pesos",
                    "turquesa"
                )
            ], md=3),
            dbc.Col([
                crear_kpi_card(
                    "Entidades Beneficiarias",
                    f"{len(df_enriquecido):,}",
                    "Departamentos, municipios y otros",
                    "magenta"
                )
            ], md=3),
            dbc.Col([
                crear_kpi_card(
                    "Promedio por Entidad",
                    formatear_millones(df_enriquecido['Total'].mean()),
                    "Millones de pesos",
                    "amarillo"
                )
            ], md=3),
            dbc.Col([
                crear_kpi_card(
                    "Concentración Top 10",
                    f"{(df_enriquecido.nlargest(10, 'Total')['Total'].sum() / df_enriquecido['Total'].sum() * 100):.1f}%",
                    "Del total distribuido",
                    "naranja"
                )
            ], md=3)
        ], className="mb-4"),

    # Tabs principales
    dbc.Tabs([

        # Tab 1: Mapas
        dbc.Tab(label="Mapas Interactivos", children=[
            dbc.Row([
                dbc.Col([
                    html.H4("Visualización Geográfica", className="mt-4 mb-3"),

                    # Controles
                    dbc.Row([
                        dbc.Col([
                            html.Label("Nivel Geográfico:", className="fw-bold"),
                            dcc.Dropdown(
                                id='nivel-geografico',
                                options=[
                                    {'label': 'Nacional (Departamentos)', 'value': 'departamental'},
                                    {'label': 'Municipal', 'value': 'municipal'}
                                ],
                                value='departamental',
                                clearable=False
                            )
                        ], md=4),
                        dbc.Col([
                            html.Label("Categoría:", className="fw-bold"),
                            dcc.Dropdown(
                                id='categoria-mapa',
                                options=[
                                    {'label': 'Total', 'value': 'Total'},
                                    {'label': 'Inversión', 'value': 'Total_Inversión'},
                                    {'label': 'Ahorro', 'value': 'Total_Ahorro'},
                                    {'label': 'No Aforados', 'value': 'Total_No_Aforados'},
                                    {'label': 'Otros', 'value': 'Total_Otros'}
                                ],
                                value='Total',
                                clearable=False
                            )
                        ], md=4),
                        dbc.Col([
                            html.Label("Escala:", className="fw-bold"),
                            dcc.Dropdown(
                                id='escala-mapa',
                                options=[
                                    {'label': 'Lineal', 'value': 'lineal'},
                                    {'label': 'Logarítmica', 'value': 'log'}
                                ],
                                value='lineal',
                                clearable=False
                            )
                        ], md=4)
                    ], className="mb-4"),

                    # Mapa
                    dcc.Loading(
                        dcc.Graph(id='mapa-principal', style={'height': '600px'}),
                        type="default"
                    )
                ])
            ])
        ]),

        # Tab 2: Análisis por Fondos
        dbc.Tab(label="Análisis por Fondos", children=[
            dbc.Row([
                dbc.Col([
                    html.H4("Distribución de Fondos", className="mt-4 mb-3"),

                    dbc.Row([
                        dbc.Col([
                            dcc.Graph(id='grafico-fondos-ranking')
                        ], md=8),
                        dbc.Col([
                            dcc.Graph(id='grafico-categorias-pie')
                        ], md=4)
                    ])
                ])
            ]),
            dbc.Row([
                dbc.Col([
                    html.H5("Detalle de Fondos", className="mt-4 mb-3"),
                    html.Div(id='tabla-fondos')
                ])
            ])
        ]),

        # Tab 3: Top Entidades
        dbc.Tab(label="Top Entidades", children=[
            dbc.Row([
                dbc.Col([
                    html.H4("Ranking de Entidades", className="mt-4 mb-3"),

                    dbc.Row([
                        dbc.Col([
                            html.Label("Seleccionar Top:", className="fw-bold"),
                            dcc.Slider(
                                id='top-n-slider',
                                min=5,
                                max=50,
                                step=5,
                                value=10,
                                marks={i: str(i) for i in range(5, 51, 5)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], md=6),
                        dbc.Col([
                            html.Label("Tipo de Entidad:", className="fw-bold"),
                            dcc.Dropdown(
                                id='tipo-entidad-filter',
                                options=[
                                    {'label': 'Todas', 'value': 'todas'},
                                    {'label': 'Solo Municipios', 'value': 'Municipio'},
                                    {'label': 'Solo Departamentos', 'value': 'Departamento'}
                                ],
                                value='todas',
                                clearable=False
                            )
                        ], md=6)
                    ], className="mb-4"),

                    dcc.Loading(
                        dcc.Graph(id='grafico-top-entidades'),
                        type="default"
                    )
                ])
            ])
        ]),

        # Tab 4: Análisis Regional
        dbc.Tab(label="Análisis Regional", children=[
            dbc.Row([
                dbc.Col([
                    html.H4("Distribución por Regiones SGR", className="mt-4 mb-3"),

                    dbc.Row([
                        dbc.Col([
                            dcc.Graph(id='grafico-regional-barras')
                        ], md=8),
                        dbc.Col([
                            dcc.Graph(id='grafico-regional-radar')
                        ], md=4)
                    ])
                ])
            ])
        ]),

        # Tab 5: Concentración
        dbc.Tab(label="Análisis de Concentración", children=[
            dbc.Row([
                dbc.Col([
                    html.H4("Análisis de Concentración de Recursos", className="mt-4 mb-3"),

                    dbc.Row([
                        dbc.Col([
                            dcc.Graph(id='grafico-lorenz')
                        ], md=6),
                        dbc.Col([
                            dcc.Graph(id='grafico-concentracion-top')
                        ], md=6)
                    ])
                ])
            ])
        ])

    ]),

    # Footer
    html.Hr(className="mt-5"),
    dbc.Row([
        dbc.Col([
            html.P([
                "Dashboard SGR-IAC | ",
                html.A("Documentación", href="#", style={'color': COLORS['turquesa'], 'textDecoration': 'none'}),
                " | ",
                html.A("Descargar Datos", href="#", style={'color': COLORS['turquesa'], 'textDecoration': 'none'})
            ], style={'textAlign': 'center', 'color': COLORS['gris_suave'], 'marginBottom': '40px'})
        ])
    ])

    ], fluid=True, style={'maxWidth': '1400px'}),

    # Footer institucional
    html.Footer([
        html.Div([
            html.Div([
                html.Div("Departamento Nacional de Planeación", style={
                    'fontSize': '9px',
                    'fontWeight': '800',
                    'letterSpacing': '0.09em',
                    'textTransform': 'uppercase',
                    'color': COLORS['turquesa'],
                    'marginBottom': '4px'
                }),
                html.Div("Dirección de Inversiones y Finanzas Públicas (DIFP)", style={
                    'fontSize': '11px',
                    'lineHeight': '1.7',
                    'color': 'rgba(255,255,255,0.7)'
                })
            ]),
            html.Div([
                html.Strong("Generado: ", style={'color': '#fff'}),
                "Mayo 2026"
            ], style={'fontSize': '11px', 'color': 'rgba(255,255,255,0.7)'})
        ], style={
            'maxWidth': '1400px',
            'margin': '0 auto',
            'display': 'flex',
            'justifyContent': 'space-between',
            'flexWrap': 'wrap',
            'gap': '16px',
            'fontSize': '11px',
            'lineHeight': '1.7'
        })
    ], style={
        'background': COLORS['gris_texto'],
        'color': 'rgba(255,255,255,0.7)',
        'padding': '36px 32px'
    })

])

# ============================================================================
# CALLBACKS
# ============================================================================

@callback(
    Output('mapa-principal', 'figure'),
    [Input('nivel-geografico', 'value'),
     Input('categoria-mapa', 'value'),
     Input('escala-mapa', 'value')]
)
def actualizar_mapa(nivel, categoria, escala):
    """Actualiza el mapa principal según los filtros"""

    if nivel == 'departamental':
        df = df_departamental.copy()
        geojson = cargar_geojson_deptos()  # Carga lazy
        locations = df['Cod_2dig']
        featureidkey = "properties.dpto_ccdgo"
        titulo_nivel = "Departamental"
    else:  # municipal
        df = df_enriquecido[df_enriquecido['Tipo_Entidad'].isin(['Municipio', 'Distrito Capital'])].copy()
        geojson = cargar_geojson_municipios()  # Carga lazy (24 MB)
        locations = df['Cod_Entidad_Norm']
        featureidkey = "properties.Cod_Entidad_Norm"
        titulo_nivel = "Municipal"

    # Preparar datos
    if categoria not in df.columns:
        categoria = 'Total'

    # Aplicar escala
    if escala == 'log':
        z_values = np.log10(df[categoria] + 1)
        colorbar_title = f"Log10<br>{categoria.replace('_', ' ')}"
    else:
        z_values = df[categoria]
        colorbar_title = f"{categoria.replace('_', ' ')}<br>(MMM COP)"

    # Crear hover text
    hover_texts = []
    for _, row in df.iterrows():
        if nivel == 'departamental':
            texto = f"<b>{row['Departamento']}</b><br>"
            texto += f"<b>Total: {formatear_millones(row[categoria])}</b><br>"
            texto += f"Región: {row['Region_SGR']}<br>"
        else:
            texto = f"<b>{row['Entidad']}</b><br>"
            texto += f"Departamento: {row['Departamento']}<br>"
            texto += f"<b>Total: {formatear_millones(row[categoria])}</b><br>"
        hover_texts.append(texto)

    # Crear figura
    fig = go.Figure()

    # Escala de colores personalizada DNP (turquesa a magenta)
    colorscale_dnp = [
        [0.0, '#e8f9f9'],  # Turquesa muy claro
        [0.25, '#80e1e0'], # Turquesa claro
        [0.5, COLORS['turquesa']], # Turquesa
        [0.75, '#fe7ba9'], # Magenta claro
        [1.0, COLORS['magenta']]  # Magenta
    ]

    fig.add_trace(go.Choropleth(
        geojson=geojson,
        locations=locations,
        z=z_values,
        featureidkey=featureidkey,
        colorscale=colorscale_dnp,
        text=hover_texts,
        hovertemplate='%{text}<extra></extra>',
        marker_line_color='white',
        marker_line_width=0.5 if nivel == 'departamental' else 0.1,
        colorbar=dict(
            title=dict(text=colorbar_title, side="right"),
            thickness=15,
            len=0.7
        )
    ))

    fig.update_geos(
        fitbounds="locations",
        visible=False,
        projection_type="mercator"
    )

    titulo = f"Distribución {titulo_nivel} - {categoria.replace('_', ' ')}"

    fig.update_layout(
        title={
            'text': titulo,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        geo=dict(center=dict(lat=4.5, lon=-74), projection_scale=4.5),
        margin=dict(l=0, r=0, t=50, b=0),
        height=600,
        paper_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

@callback(
    Output('grafico-fondos-ranking', 'figure'),
    Input('categoria-mapa', 'value')  # Dummy input para cargar al inicio
)
def crear_ranking_fondos(_):
    """Crea gráfico de ranking de fondos"""

    df = df_fondos_stats.nlargest(15, 'Total (M COP)').copy()

    fig = go.Figure()

    # Escala de colores DNP para barras
    colorscale_barras = [
        [0.0, '#e8f9f9'],
        [0.5, COLORS['turquesa']],
        [1.0, COLORS['magenta']]
    ]

    fig.add_trace(go.Bar(
        x=df['Total (M COP)'] / 1_000_000,
        y=df['Fondo'],
        orientation='h',
        marker=dict(
            color=df['Total (M COP)'],
            colorscale=colorscale_barras,
            showscale=False
        ),
        text=[formatear_millones(val) for val in df['Total (M COP)']],
        textposition='outside',
        textfont=dict(color=COLORS['gris_texto'], weight=700),
        hovertemplate='<b>%{y}</b><br>Total: %{text}<extra></extra>'
    ))

    fig.update_layout(
        title={
            'text': "Top 15 Fondos por Total Distribuido",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        xaxis_title="Miles de Millones COP (MMM)",
        yaxis_title="",
        height=500,
        margin=dict(l=300),
        yaxis=dict(autorange="reversed"),
        paper_bgcolor=COLORS['blanco'],
        plot_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

@callback(
    Output('grafico-categorias-pie', 'figure'),
    Input('categoria-mapa', 'value')  # Dummy input
)
def crear_pie_categorias(_):
    """Crea gráfico de pie por categorías"""

    categorias = {
        'Inversión': df_enriquecido['Total_Inversión'].sum(),
        'Ahorro': df_enriquecido['Total_Ahorro'].sum(),
        'No Aforados': df_enriquecido['Total_No_Aforados'].sum(),
        'Otros': df_enriquecido['Total_Otros'].sum()
    }

    df_cat = pd.DataFrame(list(categorias.items()), columns=['Categoría', 'Total'])
    df_cat = df_cat[df_cat['Total'] > 0]

    fig = go.Figure()

    # Colores DNP para categorías
    colores_categorias = [
        COLORS['turquesa'],   # Inversión
        COLORS['magenta'],    # Ahorro
        COLORS['amarillo'],   # No Aforados
        COLORS['naranja']     # Otros
    ]

    fig.add_trace(go.Pie(
        labels=df_cat['Categoría'],
        values=df_cat['Total'],
        hole=0.4,
        marker=dict(
            colors=colores_categorias[:len(df_cat)],
            line=dict(color=COLORS['blanco'], width=2)
        ),
        textinfo='label+percent',
        textfont=dict(size=11, family='Nunito Sans', color=COLORS['gris_texto']),
        hovertemplate='<b>%{label}</b><br>Total: %{value:,.0f}<br>%{percent}<extra></extra>'
    ))

    fig.update_layout(
        title={
            'text': "Distribución por Categoría",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        height=400,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5),
        paper_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

@callback(
    Output('grafico-top-entidades', 'figure'),
    [Input('top-n-slider', 'value'),
     Input('tipo-entidad-filter', 'value')]
)
def crear_top_entidades(top_n, tipo_entidad):
    """Crea gráfico de top entidades"""

    df = df_enriquecido.copy()

    if tipo_entidad != 'todas':
        df = df[df['Tipo_Entidad'] == tipo_entidad]

    df_top = df.nlargest(top_n, 'Total')

    fig = go.Figure()

    # Escala de colores DNP turquesa-amarillo
    colorscale_top = [
        [0.0, '#e8f9f9'],
        [0.5, COLORS['turquesa']],
        [1.0, COLORS['amarillo']]
    ]

    fig.add_trace(go.Bar(
        x=df_top['Total'] / 1_000_000,
        y=df_top['Entidad'],
        orientation='h',
        marker=dict(
            color=df_top['Total'],
            colorscale=colorscale_top,
            showscale=True,
            colorbar=dict(
                title=dict(
                    text="Total (MMM)",
                    font=dict(family='Nunito Sans', size=11)
                )
            )
        ),
        text=[formatear_millones(val) for val in df_top['Total']],
        textposition='outside',
        textfont=dict(color=COLORS['gris_texto'], weight=700)
    ))

    fig.update_layout(
        title={
            'text': f"Top {top_n} Entidades por Total Recursos",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        xaxis_title="Miles de Millones COP (MMM)",
        yaxis_title="",
        height=max(400, top_n * 20),
        margin=dict(l=250),
        yaxis=dict(autorange="reversed"),
        paper_bgcolor=COLORS['blanco'],
        plot_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

@callback(
    Output('grafico-regional-barras', 'figure'),
    Input('categoria-mapa', 'value')  # Dummy input
)
def crear_regional_barras(_):
    """Crea gráfico regional de barras"""

    df = df_regional[df_regional['Region_SGR'] != 'Sin Región'].copy()
    df = df.sort_values('Total', ascending=True)

    fig = go.Figure()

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
        x=df['Total'] / 1_000_000,
        y=df['Region_SGR'],
        orientation='h',
        marker=dict(color=colors),
        text=[formatear_millones(val) for val in df['Total']],
        textposition='outside',
        textfont=dict(color=COLORS['gris_texto'], weight=700)
    ))

    fig.update_layout(
        title={
            'text': "Distribución de Recursos por Región SGR",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        xaxis_title="Miles de Millones COP (MMM)",
        yaxis_title="",
        height=400,
        margin=dict(l=150),
        paper_bgcolor=COLORS['blanco'],
        plot_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

@callback(
    Output('grafico-regional-radar', 'figure'),
    Input('categoria-mapa', 'value')  # Dummy input
)
def crear_regional_radar(_):
    """Crea gráfico radar de regiones"""

    df = df_regional[df_regional['Region_SGR'] != 'Sin Región'].copy()

    # Normalizar valores a 0-100
    categorias = ['Total_Inversión', 'Total_Ahorro', 'Total_Otros']

    fig = go.Figure()

    for _, row in df.iterrows():
        valores = []
        for cat in categorias:
            if cat in row:
                valores.append(row[cat] / 1_000_000)
            else:
                valores.append(0)

        fig.add_trace(go.Scatterpolar(
            r=valores,
            theta=['Inversión', 'Ahorro', 'Otros'],
            fill='toself',
            name=row['Region_SGR']
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, color=COLORS['gris_suave']),
            angularaxis=dict(color=COLORS['gris_texto'])
        ),
        title={
            'text': "Comparación Regional por Categoría",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        height=400,
        showlegend=True,
        legend=dict(font=dict(family='Nunito Sans', size=10)),
        paper_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

@callback(
    Output('grafico-lorenz', 'figure'),
    Input('categoria-mapa', 'value')  # Dummy input
)
def crear_curva_lorenz(_):
    """Crea curva de Lorenz"""

    df = df_enriquecido[df_enriquecido['Tipo_Entidad'].isin(['Municipio', 'Departamento', 'Distrito Capital'])].copy()
    df = df.sort_values('Total')

    total_recursos = df['Total'].sum()
    df['acum_pct_entidades'] = np.arange(1, len(df) + 1) / len(df) * 100
    df['acum_pct_recursos'] = df['Total'].cumsum() / total_recursos * 100

    fig = go.Figure()

    # Línea de equidad perfecta
    fig.add_trace(go.Scatter(
        x=[0, 100],
        y=[0, 100],
        mode='lines',
        name='Equidad perfecta',
        line=dict(color=COLORS['gris_suave'], dash='dash', width=2)
    ))

    # Curva de Lorenz
    fig.add_trace(go.Scatter(
        x=df['acum_pct_entidades'],
        y=df['acum_pct_recursos'],
        mode='lines',
        name='Distribución real',
        fill='tonexty',
        fillcolor=f"rgba(0, 195, 193, 0.15)",
        line=dict(color=COLORS['turquesa'], width=3)
    ))

    fig.update_layout(
        title={
            'text': "Curva de Lorenz - Concentración de Recursos",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        xaxis_title="% Acumulado de Entidades",
        yaxis_title="% Acumulado de Recursos",
        height=400,
        showlegend=True,
        legend=dict(font=dict(family='Nunito Sans', size=11)),
        paper_bgcolor=COLORS['blanco'],
        plot_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto']),
        xaxis=dict(gridcolor=COLORS['gris_claro']),
        yaxis=dict(gridcolor=COLORS['gris_claro'])
    )

    return fig

@callback(
    Output('grafico-concentracion-top', 'figure'),
    Input('categoria-mapa', 'value')  # Dummy input
)
def crear_concentracion_top(_):
    """Crea gráfico de concentración por Top N%"""

    df = df_enriquecido[df_enriquecido['Tipo_Entidad'].isin(['Municipio', 'Departamento', 'Distrito Capital'])].copy()
    total = df['Total'].sum()

    percentiles = [1, 5, 10, 20, 30, 40, 50]
    concentraciones = []

    for p in percentiles:
        n = int(len(df) * p / 100)
        if n > 0:
            top_n_total = df.nlargest(n, 'Total')['Total'].sum()
            concentraciones.append((top_n_total / total) * 100)
        else:
            concentraciones.append(0)

    fig = go.Figure()

    # Escala magenta-amarillo para concentración
    colorscale_concentracion = [
        [0.0, '#fef1f9'],
        [0.5, COLORS['magenta']],
        [1.0, COLORS['amarillo']]
    ]

    fig.add_trace(go.Bar(
        x=[f"Top {p}%" for p in percentiles],
        y=concentraciones,
        marker=dict(
            color=concentraciones,
            colorscale=colorscale_concentracion,
            showscale=False
        ),
        text=[f"{c:.1f}%" for c in concentraciones],
        textposition='outside',
        textfont=dict(color=COLORS['gris_texto'], weight=700)
    ))

    fig.update_layout(
        title={
            'text': "Concentración de Recursos por Top N%",
            'font': {'size': 18, 'color': COLORS['gris_texto'], 'family': 'Nunito Sans'}
        },
        xaxis_title="Percentil de Entidades",
        yaxis_title="% del Total de Recursos",
        height=400,
        yaxis=dict(range=[0, 100], gridcolor=COLORS['gris_claro']),
        xaxis=dict(gridcolor=COLORS['gris_claro']),
        paper_bgcolor=COLORS['blanco'],
        plot_bgcolor=COLORS['blanco'],
        font=dict(family='Nunito Sans', color=COLORS['gris_texto'])
    )

    return fig

# ============================================================================
# EJECUTAR APP
# ============================================================================

if __name__ == '__main__':
    import os

    # Configuración para producción o desarrollo
    debug_mode = os.getenv('DASH_DEBUG', 'True').lower() == 'true'
    host = os.getenv('DASH_HOST', '0.0.0.0')  # 0.0.0.0 para Fly.io
    port = int(os.getenv('PORT', 8050))  # Fly.io usa PORT por defecto

    print("\n" + "="*80)
    print("DASHBOARD SGR-IAC - INICIANDO")
    print("="*80)
    print(f"\n[*] Modo: {'DESARROLLO' if debug_mode else 'PRODUCCIÓN'}")
    print(f"[*] Dashboard disponible en: http://{host}:{port}")
    print("[*] Presiona Ctrl+C para detener el servidor\n")

    app.run_server(debug=debug_mode, host=host, port=port)
