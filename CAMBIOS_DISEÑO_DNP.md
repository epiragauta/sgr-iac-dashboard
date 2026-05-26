# Actualización de Diseño Dashboard IAC - Paleta DNP 2026

## Fecha
Mayo 2026

## Cambios Aplicados

### 1. Paleta de Colores DNP 2026 / BDC GOV.CO v5.0

Se implementó la paleta oficial del Departamento Nacional de Planeación:

#### Colores Principales
- **Turquesa** (`#00c3c1`) - Innovación y apertura
- **Magenta** (`#fe1b7b`) - Inclusión y transformación
- **Amarillo** (`#ffca00`) - Desarrollo y esperanza

#### Colores Secundarios
- **Naranja** (`#fbb03b`)
- **Morado** (`#7f47dd`)

#### Colores Neutros
- **Fondo warm** (`#f5f2e9`)
- **Blanco** (`#ffffff`)
- **Gris texto** (`#3d3d3d`)
- **Gris medio** (`#5e5e5e`)
- **Gris suave** (`#9b9b9b`)
- **Gris claro** (`#ebebeb`)

### 2. Tipografía

- **Fuente**: Nunito Sans (Google Fonts)
- **Pesos**: 400, 600, 700, 800, 900
- Aplicada globalmente a todos los elementos del dashboard

### 3. Elementos de Marca

#### Franja Tricolor Diagonal
- Implementada en la parte superior del dashboard
- Gradiente diagonal con los tres colores principales (turquesa, magenta, amarillo)
- Altura: 6px
- **Ángulo**: 105 grados

#### Navegación
- **Badge "SGR"** con fondo turquesa
- Tipografía bold y uppercase con letter-spacing
- Posición sticky
- Fondo blanco con sombra sutil

### 4. Componentes Actualizados

#### KPI Cards
- Fondo cálido (`#f5f2e9`)
- Borde inferior de color según categoría (turquesa, magenta, amarillo, naranja)
- Tipografía con jerarquía clara:
  - Título: 9px, uppercase, bold
  - Valor: 28px, extra bold
  - Subtítulo: 10px, gris suave

#### Gráficos Plotly

**Mapas Coropléticos:**
- Escala de colores: turquesa → magenta (5 niveles)
- Fondo blanco
- Fuente Nunito Sans

**Gráficos de Barras:**
- Escala de colores DNP personalizada según el tipo:
  - Fondos: turquesa → magenta
  - Top entidades: turquesa → amarillo
  - Concentración: magenta → amarillo
- Texto en gris texto (`#3d3d3d`)

**Gráfico de Pie (Categorías):**
- Colores: turquesa (Inversión), magenta (Ahorro), amarillo (No Aforados), naranja (Otros)
- Bordes blancos entre sectores

**Gráfico Regional:**
- Colores específicos por región:
  - Caribe: `#FF6B6B`
  - Pacífico: `#4ECDC4`
  - Andina: `#45B7D1`
  - Orinoquía: `#FFA07A`
  - Amazonía: `#98D8C8`
  - Insular: `#F7DC6F`

**Curva de Lorenz:**
- Línea turquesa con relleno semi-transparente
- Línea de equidad gris discontinua
- Grillas sutiles en gris claro

### 5. Layout Global

#### Hero Section
- Eyebrow text turquesa (uppercase, letter-spacing)
- Título principal con énfasis en magenta
- Subtítulo en gris medio
- Espaciado generoso

#### Tabs
- Bordes inferiores en lugar de fondo
- Color activo: turquesa
- Peso tipográfico: 700
- Transición suave en hover

#### Footer Institucional
- Fondo gris texto (`#3d3d3d`)
- Texto blanco con opacidad 70%
- Badge turquesa para "Departamento Nacional de Planeación"
- Información de generación y fuente

### 6. Correcciones Técnicas

#### Fix Códigos Departamentales
- Corregido el mapeo de códigos de 2 dígitos para departamentos
- Aplicado `.str.zfill(5)` antes de extraer primeros 2 caracteres
- **Afecta**: Antioquia (05) y Atlántico (08) ahora se visualizan correctamente

**Archivos actualizados:**
- `scripts/03_generacion_mapas.py` (líneas 138, 481)
- `scripts/04_dashboard_sgr_iac.py` (línea 67)

## Comparación Visual

### Antes
- Bootstrap genérico
- Colores: violetas/azules genéricos
- Sin identidad visual DNP
- Fuente: sistema por defecto

### Después
- Paleta DNP 2026 oficial
- Franja tricolor característica
- Fuente Nunito Sans
- Coherencia con pgn-bitacora
- Identidad visual gubernamental

## Archivos Modificados

1. `scripts/03_generacion_mapas.py` - Fix códigos departamentales
2. `scripts/04_dashboard_sgr_iac.py` - Rediseño completo con paleta DNP

## Testing

El dashboard ha sido probado y funciona correctamente en:
- http://127.0.0.1:8050

## Próximos Pasos (Opcional)

1. **Layout**: Evaluar si aplicar el layout de secciones de pgn-bitacora
2. **Componentes adicionales**: Badges, etiquetas y tarjetas con estilo DNP
3. **Animaciones**: Efectos hover y transiciones similares a pgn-bitacora
4. **Responsividad**: Ajustes para dispositivos móviles
5. **Assets externos**: Considerar extraer CSS a archivo externo

## Referencias

- Proyecto base: `C:\ws\dnp\ws\pgn-bitacora\frontend\index.html`
- Paleta: DNP 2026 / BDC GOV.CO v5.0
- Fuente: Nunito Sans (Google Fonts)

---

**Generado**: Mayo 2026
**Por**: Claude Code (Análisis SGR-IAC)
