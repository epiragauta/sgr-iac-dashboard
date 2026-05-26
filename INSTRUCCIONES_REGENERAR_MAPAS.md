# Instrucciones para Regenerar Mapas Optimizados

## ✅ Script Ya Optimizado

El script `03_generacion_mapas.py` ya ha sido optimizado para usar CDN de Plotly.js, lo que reduce el tamaño de los archivos HTML en aproximadamente 50-60%.

## 🚀 Pasos para Regenerar

### 1. (Opcional) Guardar estado actual para comparación

```bash
cd C:\ws\dnp\ws\data\iac
python comparar_tamanios.py --guardar
```

Esto guardará los tamaños actuales de los archivos para poder compararlos después.

### 2. Regenerar todos los mapas

```bash
python scripts/03_generacion_mapas.py
```

El script generará:
- 6 mapas principales
- 10 mapas departamentales (Top 10)
- 1 índice HTML

**Tiempo estimado:** 2-5 minutos

### 3. Verificar la reducción de tamaño

```bash
python comparar_tamanios.py --comparar
```

Esto mostrará una tabla comparativa con:
- Tamaño antes vs después por archivo
- Porcentaje de reducción
- Total ahorrado

### 4. Visualizar los mapas

Abrir en el navegador:
```
C:\ws\dnp\ws\data\iac\outputs\mapas\indice_mapas.html
```

## 📊 Resultados Esperados

### Antes de la Optimización
- Mapa departamental: ~5.7 MB
- Mapa municipal: ~13 MB
- **Total**: ~40 MB

### Después de la Optimización
- Mapa departamental: ~2.5 MB (↓ 56%)
- Mapa municipal: ~10 MB (↓ 23%)
- **Total**: ~15-18 MB (↓ 55%)

## ⚠️ Requisito Importante

Los mapas optimizados **requieren conexión a Internet** para funcionar, ya que cargan Plotly.js desde CDN.

Si necesitas mapas que funcionen **sin Internet**:

1. Revierte la optimización editando `scripts/03_generacion_mapas.py`
2. Cambia todas las líneas:
   ```python
   fig.write_html(str(output), include_plotlyjs='cdn')
   ```
   Por:
   ```python
   fig.write_html(str(output))
   ```
3. Regenera los mapas

O consulta `GUIA_OPTIMIZACION_MAPAS.md` para otras opciones de optimización offline.

## 🔧 Solución de Problemas

### Error: "Módulo no encontrado"
```bash
pip install pandas plotly
```

### Error: "Archivo GeoJSON no encontrado"
Asegúrate de haber ejecutado los scripts previos:
```bash
python scripts/02_preparacion_datos_geo.py
```

### Los mapas no se visualizan
- Verifica que tengas conexión a Internet
- Prueba con otro navegador
- Revisa la consola del navegador (F12) para errores

### Quiero revertir a la versión original
```bash
# Los mapas originales siguen en outputs/mapas/
# Solo elimina y regenera si quieres versión sin CDN
```

## 📁 Ubicación de Archivos

```
iac/
├── scripts/
│   └── 03_generacion_mapas.py          ← Script optimizado
├── outputs/
│   └── mapas/                          ← Mapas generados aquí
│       ├── indice_mapas.html          ← Índice principal
│       ├── mapa_nacional_*.html       ← Mapas nacionales
│       └── departamentales/           ← Mapas departamentales
├── comparar_tamanios.py                ← Script de comparación
├── GUIA_OPTIMIZACION_MAPAS.md          ← Guía completa
└── INSTRUCCIONES_REGENERAR_MAPAS.md    ← Este archivo
```

## 💡 Próximos Pasos Opcionales

Para optimización adicional, consulta `GUIA_OPTIMIZACION_MAPAS.md` para:

- Simplificar geometrías GeoJSON (reducción adicional 20-30%)
- Usar librería compartida para modo offline
- Configuraciones avanzadas de Plotly

---

**Última actualización:** Mayo 23, 2026
