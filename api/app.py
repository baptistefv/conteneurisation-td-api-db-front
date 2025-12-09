import os
from flask import Flask, jsonify
import psycopg2 
from psycopg2 import OperationalError # Importation explicite pour une meilleure gestion des erreurs
import time

# --- Configuration et variables d'environnement ---
# 1. Lecture des variables d'environnement pour la connexion à la DB
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_USER = os.environ.get('DB_USER', 'user')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'password')
DB_NAME = os.environ.get('DB_NAME', 'app_db')
API_PORT = os.environ.get('API_PORT', '5000') # Utilisé pour le démarrage de l'API (port http)

app = Flask(__name__)

def get_db_connection(max_retries=5):
    """Tente de se connecter à la base de données avec des tentatives (retry logic)."""
    conn = None
    for attempt in range(max_retries):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            return conn
        except OperationalError as e:
            # Gère spécifiquement l'erreur de non-connexion (DB non prête)
            if attempt < max_retries - 1:
                # print(f"Tentative de connexion DB échouée ({attempt + 1}/{max_retries}). Attente de 2s...")
                time.sleep(2)
            else:
                # Si toutes les tentatives ont échoué, on remonte l'erreur
                raise e
    return None

# --- Routes de l'API ---

@app.route('/status')
def status():
    """Route /status : Renvoie un message 'OK' pour indiquer que l'API est disponible."""
    try:
        # Tente une seule fois la connexion pour ne pas bloquer l'appel /status
        conn = get_db_connection(max_retries=1) 
        if conn:
            conn.close()
            # Renvoie OK et indique que la DB est connectée
            return jsonify({"message": "OK", "db_status": "Connected"}), 200 
        else:
            # Si get_db_connection retourne None après 1 tentative
            return jsonify({"message": "Error", "db_status": "Failed to connect"}), 503
    except OperationalError as e:
        # Erreur spécifique de connexion à la base de données
        return jsonify({"message": "Error", "db_status": f"DB connection failed: {e}"}), 500
    except Exception as e:
        # Autres erreurs
        return jsonify({"message": "Error", "db_status": f"API error: {e}"}), 500

@app.route('/items')
def items():
    """Route /items : Renvoie une liste d'objets stockés en base de données."""
    items_list = []
    conn = None
    try:
        conn = get_db_connection() # Utilise la logique de retry ici
        if not conn:
             return jsonify({"error": "Service indisponible", "details": "Impossible de se connecter à la base de données"}), 503

        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM items;") 
        items_list = [{"id": row[0], "name": row[1]} for row in cursor.fetchall()]
        cursor.close()
        return jsonify(items_list)
        
    except Exception as e:
        # En cas d'erreur lors de l'exécution de la requête ou de la connexion
        return jsonify({"error": "Could not retrieve items", "details": str(e)}), 500
    finally:
        if conn:
            conn.close()

# --- Démarrage de l'application ---

if __name__ == '__main__':
    # REMARQUE : Pour une application conteneurisée en production, il est recommandé
    # d'utiliser un serveur WSGI comme Gunicorn ou Waitress plutôt que app.run().
    # Pour ce TD, app.run() est suffisant.
    app.run(host='0.0.0.0', port=API_PORT)