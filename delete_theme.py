import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "scores.db")

def delete_theme(theme_name):
    conn = sqlite3.connect(DB_PATH)
    try:
        # Supprimer le thème de la table themes (insensible à la casse)
        conn.execute("DELETE FROM themes WHERE LOWER(name) = LOWER(?)", (theme_name,))
        conn.commit()
        print(f"Thème '{theme_name}' supprimé avec succès!")
    except Exception as e:
        print(f"Erreur: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    delete_theme("football")
