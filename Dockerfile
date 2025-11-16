# -------------------------------
# Etapa 1: construir imagen base
# -------------------------------
FROM python:3.12-slim

# Evitar buffers en logs
ENV PYTHONUNBUFFERED=1

# Variables locales
ENV POETRY_VIRTUALENVS_CREATE=false

# Dependencias del sistema necesarias para matplotlib, MySQL y Pillow
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libssl-dev \
    libffi-dev \
    default-libmysqlclient-dev \
    libmariadb-dev-compat \
    libfreetype6-dev \
    libpng-dev \
    pkg-config \
    git \
    && rm -rf /var/lib/apt/lists/*


# Carpeta de la aplicación
WORKDIR /app

# Copiar requirements primero para aprovechar cache
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo el proyecto
COPY . .

# Crear carpeta para archivos estáticos
RUN mkdir -p /app/static

# Puerto expuesto
EXPOSE 8000

# Comando para correr Gunicorn
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
