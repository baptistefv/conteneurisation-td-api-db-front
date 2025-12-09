import os
from flask import Flask, jsonify
import psycopg2 
import time

# 1. Lecture des variables d'environnement pour la connexion à la DB (Étape 1)
# Ces valeurs sont définies dans docker-compose.yml (Étape 3)
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_USER = os.environ.get('DB_USER', 'user')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'password')
DB_NAME = os.environ.get('DB_NAME', 'app_db')
API_PORT = os.environ.get('API_PORT', '5000')

app = Flask(__name__)

def get_db_connection(max_retries=5):
    """Tente de se connecter à la base de données avec des tentatives."""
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
        except psycopg2.OperationalError as e:
            if attempt < max_retries - 1:
                print(f"Tentative de connexion DB échouée ({attempt + 1}/{max_retries}). Attente de 2s...")
                time.sleep(2)
            else:
                raise e
    return None

@app.route('/status')
def status():
    [cite_start]"""Route /status : Renvoie 'OK' pour indiquer que l'API est disponible[cite: 13]."""
    try:
        conn = get_db_connection(max_retries=1) # Tente une seule fois pour le statut
        if conn:
            conn.close()
            return jsonify({"message": "OK", "db_status": "Connected"}), 200 # OK si l'API est disponible
        else:
            return jsonify({"message": "Error", "db_status": "Failed to connect after retries"}), 503
    except Exception as e:
        return jsonify({"message": "Error", "db_status": str(e)}), 500

@app.route('/items')
def items():
    [cite_start]"""Route /items : Renvoie une liste d’objets stockés en base de données[cite: 14, 15]."""
    items_list = []
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM items;") # Suppose une table 'items'
        items_list = [{"id": row[0], "name": row[1]} for row in cursor.fetchall()]
        cursor.close()
    except Exception as e:
        # En cas d'erreur de DB, renvoie un message d'erreur
        return jsonify({"error": "Could not retrieve items", "details": str(e)}), 500
    finally:
        if conn:
            conn.close()

    return jsonify(items_list)

if __name__ == '__main__':
    # Démarre l'application sur le port spécifié
    app.run(host='0.0.0.0', port=API_PORT)