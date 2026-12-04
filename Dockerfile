# Servicio de predicción ENEIC (Plumber en R + modelo en Python) para Render
# Imagen base: R 4.4.2 sobre Ubuntu 24.04 (incluye Python 3.12)
FROM rocker/r-ver:4.4.2

# Python, herramientas para el entorno virtual y libpython (reticulate la necesita)
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip libpython3-dev \
 && rm -rf /var/lib/apt/lists/*

# Paquetes de R (binarios precompilados)
RUN install2.r --error --skipinstalled plumber reticulate

# Entorno de Python con las versiones exactas del modelo
WORKDIR /app
COPY requirements.txt .
RUN python3 -m venv .venv \
 && .venv/bin/pip install --no-cache-dir --upgrade pip \
 && .venv/bin/pip install --no-cache-dir -r requirements.txt

# Código y modelo
COPY . .

# Render asigna el puerto en la variable PORT; HOST abre el servicio hacia afuera
ENV HOST=0.0.0.0
ENV PORT=8000
EXPOSE 8000
CMD ["Rscript", "iniciar.R"]
