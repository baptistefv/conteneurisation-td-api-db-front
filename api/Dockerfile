# ÉTAPE 1: builder (Installation des dépendances)
# On utilise une image "slim" pour commencer
FROM python:3.11-slim-buster AS builder 

# Définition de l'environnement de travail dans cette étape
WORKDIR /app

# Copie des dépendances
COPY requirements.txt .

# Installation des dépendances. On installe les outils de build (gcc, python3-dev) 
# et libpq-dev (nécessaire à psycopg2) TEMPORAIREMENT.
# Ensuite, on nettoie (autoremove) pour ne pas encombrer l'étape finale.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc python3-dev libpq-dev \
    && pip install --no-cache-dir -r requirements.txt \
    && apt-get remove -y gcc python3-dev \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*


# --- Début du build multiétapes ---

# ÉTAPE 2: final (Exécution de l'application)
# Utilisation de la même base légère, mais sans les outils de build.
FROM python:3.11-slim-buster

# Installation des dépendances d'exécution (libpq-dev est nécessaire pour psycopg2 à l'exécution)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Création d'un utilisateur non-root 'appuser' (Bonne pratique de sécurité) [cite: 8]
RUN useradd -ms /bin/bash appuser

# Définir le répertoire de travail pour l'image finale
WORKDIR /app

# Copie uniquement des dépendances installées depuis l'étape 'builder'
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages

# Copie du code de l'application
COPY app.py .

# Exécuter le conteneur sous l'utilisateur non-root
USER appuser

# Déclaration du port d'écoute (celui utilisé par Flask dans app.py)
EXPOSE 5000

# Commande de démarrage
CMD ["python", "app.py"]