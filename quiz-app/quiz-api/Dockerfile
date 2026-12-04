
# Image de l'API basée sur Python
FROM python:3.13-alpine

# Répertoire de travail dans le conteneur
WORKDIR /app

# Copie du fichier des dépendances
COPY requirements.txt requirements.txt

# Installation des dépendances
RUN pip install -r requirements.txt

# Création d'une base de données vide
RUN touch quiz.db

# Variables d'environnement de production
ENV FLASK_DEBUG=0
ENV FLASK_ENV=production
ENV FLASK_APP=app.py

# Copie du code source
COPY . .

# Informations sur l'image
LABEL maintainer="kadir_mohamed" \
      version="1.0"

# Démarrage du serveur Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app", "--log-level", "info", "--error-logfile", "-", "--access-logfile", "-"]
