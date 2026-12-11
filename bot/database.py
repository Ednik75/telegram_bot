import os
import sqlite3
from contextlib import closing

# Le fichier de base est créé à la racine du projet (ignoré par Git grâce à *.db)
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "scores.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Crée la table des scores si elle n'existe pas encore."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS scores (
                user_id INTEGER PRIMARY KEY,
                nom TEXT NOT NULL,
                bonnes_reponses INTEGER NOT NULL DEFAULT 0,
                total_reponses INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def enregistrer_reponse(user_id, nom, est_correcte):
    """Ajoute une réponse au score de l'utilisateur (le crée s'il n'existe pas)."""
    bonne = 1 if est_correcte else 0
    with closing(get_connection()) as conn:
        conn.execute(
            """
            INSERT INTO scores (user_id, nom, bonnes_reponses, total_reponses)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(user_id) DO UPDATE SET
                nom = excluded.nom,
                bonnes_reponses = bonnes_reponses + excluded.bonnes_reponses,
                total_reponses = total_reponses + 1
            """,
            (user_id, nom, bonne),
        )
        conn.commit()


def lire_score(user_id):
    """Retourne (bonnes_reponses, total_reponses), ou None si l'utilisateur est inconnu."""
    with closing(get_connection()) as conn:
        ligne = conn.execute(
            "SELECT bonnes_reponses, total_reponses FROM scores WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    return ligne
