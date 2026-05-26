# Guía de Despliegue en Fly.io

## Requisitos Previos

1. **Instalar Fly.io CLI:**
   ```bash
   # Windows (PowerShell)
   iwr https://fly.io/install.ps1 -useb | iex

   # macOS/Linux
   curl -L https://fly.io/install.sh | sh
   ```

2. **Crear cuenta en Fly.io:**
   - Visita https://fly.io/app/sign-up
   - Registra tu cuenta (gratuita para comenzar)

## Paso 1: Autenticación

```bash
# Iniciar sesión en Fly.io
flyctl auth login
```

Esto abrirá tu navegador para autenticar.

## Paso 2: Verificar Configuración

Asegúrate de estar en el directorio del proyecto:

```bash
cd C:\ws\dnp\ws\data\iac
```

Verifica que existan los archivos:
- ✅ `Dockerfile` - Configuración de contenedor
- ✅ `fly.toml` - Configuración de Fly.io
- ✅ `.dockerignore` - Archivos a excluir

## Paso 3: Crear/Configurar App en Fly.io

### Opción A: Si la app NO existe aún

```bash
# Crear nueva app
flyctl apps create sgr-iac-dashboard

# Asignar dirección IPv4 (necesario para HTTP)
flyctl ips allocate-v4 -a sgr-iac-dashboard

# Asignar dirección IPv6 (automático usualmente)
flyctl ips allocate-v6 -a sgr-iac-dashboard
```

### Opción B: Si la app YA existe

```bash
# Verificar estado de la app
flyctl status -a sgr-iac-dashboard

# Ver apps existentes
flyctl apps list
```

## Paso 4: Verificar Datos Necesarios

El dashboard requiere estos archivos/directorios:

```
iac/
├── data/
│   ├── geo/
│   │   ├── departamentos_sgr.geojson
│   │   └── municipios_sgr.geojson
│   └── processed/
│       ├── iac_enriquecido.csv
│       ├── iac_departamental.csv
│       ├── iac_regional.csv
│       └── fondos_estadisticas.csv
├── scripts/
│   └── 04_dashboard_sgr_iac.py
└── requirements.txt
```

**Si no existen**, ejecuta primero:
```bash
python scripts/01_eda_sgr_iac.py
python scripts/02_preparacion_datos_geo.py
```

## Paso 5: Desplegar

```bash
# Desplegar la aplicación
flyctl deploy -a sgr-iac-dashboard
```

Este comando:
1. Construye la imagen Docker
2. Sube la imagen al registro de Fly.io
3. Despliega en la región configurada (iad = Virginia, USA)
4. Inicia la aplicación

**Tiempo estimado:** 3-5 minutos

## Paso 6: Verificar Despliegue

```bash
# Ver logs en tiempo real
flyctl logs -a sgr-iac-dashboard

# Abrir en navegador
flyctl open -a sgr-iac-dashboard

# Ver estado
flyctl status -a sgr-iac-dashboard
```

## Acceso a la Aplicación

La app estará disponible en:
```
https://sgr-iac-dashboard.fly.dev
```

## Configuración de Recursos

### Ver configuración actual
```bash
flyctl scale show -a sgr-iac-dashboard
```

### Ajustar memoria (si es necesario)
```bash
# Aumentar a 2GB (si hay errores de memoria)
flyctl scale memory 2048 -a sgr-iac-dashboard

# Reducir a 512MB (si es suficiente)
flyctl scale memory 512 -a sgr-iac-dashboard
```

### Escalar máquinas
```bash
# Ver máquinas activas
flyctl scale show -a sgr-iac-dashboard

# Cambiar a 2 máquinas (alta disponibilidad)
flyctl scale count 2 -a sgr-iac-dashboard
```

## Auto-sleep y Costos

Configuración actual en `fly.toml`:
- `auto_stop_machines = true` - Se detiene cuando no hay tráfico
- `auto_start_machines = true` - Se inicia automáticamente al recibir tráfico
- `min_machines_running = 0` - Puede detenerse completamente

**Esto minimiza costos** ya que solo pagas por tiempo activo.

## Variables de Entorno

```bash
# Ver variables actuales
flyctl secrets list -a sgr-iac-dashboard

# Agregar secretos (si fuera necesario)
flyctl secrets set VARIABLE_NAME=valor -a sgr-iac-dashboard

# Ejemplo: forzar modo producción
flyctl secrets set DASH_DEBUG=False -a sgr-iac-dashboard
```

## Actualizar Aplicación

Después de hacer cambios:

```bash
# Volver a desplegar
flyctl deploy -a sgr-iac-dashboard
```

## Solución de Problemas

### Error: "unauthorized"
```bash
# Volver a autenticar
flyctl auth login

# Verificar autenticación
flyctl auth whoami
```

### Error: "failed to fetch an image"
```bash
# Verificar Dockerfile
cat Dockerfile

# Probar build local
docker build -t sgr-iac-dashboard .
```

### La app no inicia
```bash
# Ver logs detallados
flyctl logs -a sgr-iac-dashboard

# Conectarse a la máquina
flyctl ssh console -a sgr-iac-dashboard

# Ejecutar comando manualmente
cd /app && python scripts/04_dashboard_sgr_iac.py
```

### Archivos faltantes en el contenedor
```bash
# SSH a la máquina
flyctl ssh console -a sgr-iac-dashboard

# Verificar estructura
ls -la /app/data/geo/
ls -la /app/data/processed/
```

Si faltan, asegúrate de que:
1. Los archivos existan localmente
2. No estén en `.dockerignore`

### Error de memoria
```bash
# Aumentar memoria a 2GB
flyctl scale memory 2048 -a sgr-iac-dashboard

# Volver a desplegar
flyctl deploy -a sgr-iac-dashboard
```

### Dashboard muy lento
```bash
# Ver métricas
flyctl metrics -a sgr-iac-dashboard

# Cambiar región más cercana
flyctl regions set bog -a sgr-iac-dashboard  # Bogotá
flyctl regions set mia -a sgr-iac-dashboard  # Miami
```

## Monitoreo

```bash
# Ver métricas en tiempo real
flyctl metrics -a sgr-iac-dashboard

# Ver historial de despliegues
flyctl releases -a sgr-iac-dashboard

# Revertir a versión anterior
flyctl releases rollback -a sgr-iac-dashboard
```

## Eliminar Aplicación

```bash
# Destruir app completamente
flyctl apps destroy sgr-iac-dashboard
```

## Costos Estimados

**Plan Gratuito** incluye:
- 3 máquinas compartidas (256MB RAM)
- 160 GB de transferencia
- Suficiente para demo/testing

**Plan Pay-as-you-go:**
- ~$0.02/hora por máquina (1GB RAM)
- Con auto-sleep: ~$5-15/mes para uso moderado

## Referencias

- Documentación Fly.io: https://fly.io/docs/
- Pricing: https://fly.io/docs/about/pricing/
- Dash deployment: https://fly.io/docs/languages-and-frameworks/python/

## Checklist Rápido

- [ ] Instalar Fly.io CLI
- [ ] `flyctl auth login`
- [ ] Verificar archivos: Dockerfile, fly.toml
- [ ] Generar datos: `python scripts/01_eda_sgr_iac.py` + `02_...`
- [ ] Desplegar: `flyctl deploy -a sgr-iac-dashboard`
- [ ] Verificar: `flyctl logs -a sgr-iac-dashboard`
- [ ] Abrir: `flyctl open -a sgr-iac-dashboard`
