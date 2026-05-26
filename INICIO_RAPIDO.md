# 🚀 INICIO RÁPIDO - Dashboard SGR-IAC

## 📋 Requisitos Previos

Asegúrate de tener Python 3.8+ instalado.

## 🔧 Instalación

### 1. Instalar dependencias

```bash
cd iac
pip install -r requirements.txt
```

## 🎯 Opciones de Visualización

Tienes **2 opciones** para visualizar los datos:

---

### **OPCIÓN A: Mapas Estáticos (HTML)** ⚡ Más rápido y simple

**Ventaja:** No requiere ejecutar ningún servidor, solo abrir archivos HTML.

**Cómo usarlo:**

1. Navega a la carpeta de mapas:
   ```
   iac/outputs/mapas/
   ```

2. Abre `indice_mapas.html` en tu navegador

3. Explora los 17 mapas interactivos disponibles:
   - Mapas nacionales (departamentales)
   - Mapa municipal nacional
   - Mapas regionales
   - Mapas por categoría
   - 10 mapas departamentales individuales

**Características:**
- ✅ No requiere instalación adicional
- ✅ Funciona offline
- ✅ Mapas completamente interactivos
- ✅ Tooltips detallados
- ❌ Sin filtros dinámicos globales
- ❌ Sin sincronización entre visualizaciones

---

### **OPCIÓN B: Dashboard Web Completo** 🎛️ Más funcionalidades

**Ventaja:** Interfaz integrada con filtros dinámicos, múltiples vistas y análisis avanzado.

**Cómo usarlo:**

1. Desde la carpeta `iac`, ejecuta:
   ```bash
   python scripts/04_dashboard_sgr_iac.py
   ```

2. Espera a que aparezca el mensaje:
   ```
   Dash is running on http://127.0.0.1:8050/
   ```

3. Abre tu navegador en: **http://127.0.0.1:8050**

4. Para detener el servidor: Presiona `Ctrl+C` en la terminal

**Características:**
- ✅ Interfaz unificada con 5 tabs
- ✅ Filtros dinámicos sincronizados
- ✅ KPIs en tiempo real
- ✅ Múltiples visualizaciones interactivas
- ✅ Comparaciones y rankings dinámicos
- ❌ Requiere servidor corriendo
- ❌ Ligeramente más lento en carga inicial

---

## 📊 Contenido del Dashboard (Opción B)

### **Tab 1: Mapas Interactivos**
- Selector de nivel: Departamental / Municipal
- Selector de categoría: Total / Inversión / Ahorro / Otros / No Aforados
- Selector de escala: Lineal / Logarítmica
- Mapa coroplético dinámico

### **Tab 2: Análisis por Fondos**
- Ranking de los 15 fondos principales
- Gráfico de pie por categorías
- Tabla detallada de fondos

### **Tab 3: Top Entidades**
- Slider para seleccionar Top N (5-50)
- Filtro por tipo de entidad
- Gráfico de barras horizontal

### **Tab 4: Análisis Regional**
- Gráfico de barras por región
- Gráfico radar comparativo
- 6 regiones SGR

### **Tab 5: Análisis de Concentración**
- Curva de Lorenz
- Gráfico de concentración Top N%
- Análisis de equidad

---

## 🆘 Solución de Problemas

### Error: "No module named 'dash'"
```bash
pip install dash dash-bootstrap-components
```

### Error: "No module named 'plotly'"
```bash
pip install plotly
```

### Error: "No such file or directory"
Asegúrate de estar en el directorio `iac`:
```bash
cd iac
pwd  # Debe mostrar: .../data/iac
```

### El dashboard no carga
1. Verifica que el servidor esté corriendo (mensaje en terminal)
2. Intenta otro puerto:
   ```bash
   # Edita 04_dashboard_sgr_iac.py, línea final
   app.run_server(debug=True, host='127.0.0.1', port=8051)
   ```

### Los mapas no muestran geometrías
Verifica que existan los archivos GeoJSON:
```bash
ls data/geo/
# Debe mostrar: departamentos_sgr.geojson, municipios_sgr.geojson
```

---

## 📁 Estructura de Archivos

```
iac/
├── scripts/
│   ├── 01_eda_sgr_iac.py              # Análisis exploratorio
│   ├── 02_preparacion_datos_geo.py    # Enriquecimiento geográfico
│   ├── 03_generacion_mapas.py         # Generación de mapas HTML
│   └── 04_dashboard_sgr_iac.py        # Dashboard web ← EJECUTAR ESTE
│
├── outputs/
│   └── mapas/
│       └── indice_mapas.html          # ← ABRIR ESTE (Opción A)
│
├── data/
│   ├── processed/                     # Datos procesados (CSV)
│   └── geo/                           # GeoJSON enriquecidos
│
├── requirements.txt                   # Dependencias
├── README.md                          # Documentación completa
└── INICIO_RAPIDO.md                   # Esta guía
```

---

## 💡 Recomendaciones

### Para exploración rápida:
➡️ Usa **Opción A** (mapas HTML estáticos)

### Para análisis detallado:
➡️ Usa **Opción B** (dashboard web)

### Para presentaciones:
➡️ Usa **Opción A** para capturar pantallas de mapas específicos

### Para trabajo colaborativo:
➡️ Usa **Opción B** y comparte la URL local (si están en la misma red)

---

## 🎓 Tutorial de Uso (Dashboard Web)

### Ejemplo 1: Ver distribución de fondos de inversión por departamento
1. Abrir dashboard
2. Tab "Mapas Interactivos"
3. Nivel: "Nacional (Departamentos)"
4. Categoría: "Inversión"
5. Explorar mapa con zoom y tooltips

### Ejemplo 2: Identificar Top 20 municipios
1. Tab "Top Entidades"
2. Slider: 20
3. Tipo: "Solo Municipios"
4. Ver ranking

### Ejemplo 3: Comparar regiones
1. Tab "Análisis Regional"
2. Observar gráfico de barras
3. Analizar gráfico radar para ver distribución por categoría

---

## 📞 Soporte

Para preguntas o problemas:
1. Revisar `README.md` para documentación completa
2. Revisar `outputs/mejoras_informe_propuestas.md` para contexto del proyecto
3. Verificar logs en la terminal donde corre el dashboard

---

**¡Listo para explorar los datos del SGR!** 🎉
