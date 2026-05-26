# Dockerfile para Dashboard SGR-IAC
FROM python:3.11-slim

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema necesarias para geopandas (opcional)
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo el proyecto
COPY . .

# Exponer puerto 8050 (Dash default)
EXPOSE 8050

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV DASH_DEBUG=False

# Comando para ejecutar la aplicación
CMD ["python", "scripts/04_dashboard_sgr_iac.py"]
