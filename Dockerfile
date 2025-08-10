# Dockerfile pour la machine à sous
# Note: GPIO non accessible dans Docker, utilisez le mode simulation

FROM python:3.11-slim

# Métadonnées
LABEL maintainer="Machine à Sous Project"
LABEL description="Machine à sous 5 rouleaux pour Raspberry Pi"

# Variables d'environnement
ENV PYTHONUNBUFFERED=1
ENV SIMULATE=1
ENV API_HOST=0.0.0.0
ENV API_PORT=8000
ENV WEBAPP_HOST=0.0.0.0
ENV WEBAPP_PORT=3000

# Répertoire de travail
WORKDIR /app

# Copie des fichiers de dépendances
COPY requirements.txt .

# Installation des dépendances système et Python
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

# Copie du code source
COPY . .

# Permissions d'exécution
RUN chmod +x main.py simulate.py

# Exposition des ports
EXPOSE 8000 3000

# Point d'entrée par défaut (mode simulation)
CMD ["python", "simulate.py"]

# Pour lancer l'API + webapp en production :
# CMD ["python", "main.py", "both"]
