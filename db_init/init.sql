-- Script d'initialisation du schéma de la base de données
-- Ce script sera exécuté par le conteneur PostgreSQL au démarrage.

-- Création de la table des items (pour stocker les données exposées par l'API)
CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- Insertion de quelques données initiales pour le test
-- (Utilisation de ON CONFLICT pour éviter des erreurs si le script est exécuté plusieurs fois 
-- avec des données persistantes, bien que le container le fasse une seule fois par défaut.)
INSERT INTO items (name) VALUES ('Tâche 1 à faire') ON CONFLICT (id) DO NOTHING;
INSERT INTO items (name) VALUES ('Tâche 2 à faire') ON CONFLICT (id) DO NOTHING;
INSERT INTO items (name) VALUES ('Tâche 3 à faire') ON CONFLICT (id) DO NOTHING;