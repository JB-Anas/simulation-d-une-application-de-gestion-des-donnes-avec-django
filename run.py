"""Lanceur de la Plateforme EMSI.

Usage : python run.py   (ou double-clic si .py est associé à Python)

- Vérifie que Django est installé (le propose sinon).
- Crée la base de données et les comptes de test au premier lancement.
- Ouvre le navigateur sur http://127.0.0.1:8000/ et démarre le serveur.
"""
import os
import subprocess
import sys
import threading
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "db.sqlite3")
URL = "http://127.0.0.1:8000/"
THREE_JS = os.path.join(BASE_DIR, "gestion_scolaire", "static", "gestion_scolaire", "js", "three.module.min.js")
THREE_URL = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js"


def manage(*args):
    return subprocess.call([sys.executable, "manage.py", *args], cwd=BASE_DIR)


def ensure_django():
    try:
        import django  # noqa: F401
    except ImportError:
        print("Django n'est pas installé. Installation en cours...")
        code = subprocess.call([sys.executable, "-m", "pip", "install", "django"])
        if code != 0:
            print("Échec de l'installation de Django. Lancez : pip install django")
            sys.exit(1)


def ensure_assets():
    """Télécharge Three.js (fond animé de la page de connexion) si absent."""
    if os.path.exists(THREE_JS):
        return
    print("Téléchargement de Three.js (fond animé de la connexion)...")
    try:
        import urllib.request
        os.makedirs(os.path.dirname(THREE_JS), exist_ok=True)
        urllib.request.urlretrieve(THREE_URL, THREE_JS)
        print("Three.js téléchargé.")
    except Exception as exc:
        print(f"Avertissement : téléchargement impossible ({exc}). "
              "Un dégradé statique sera affiché à la place du fond animé.")


def ensure_database():
    if not os.path.exists(DB_PATH):
        print("Base de données absente : création et insertion des données de test...")
        if manage("migrate") != 0:
            sys.exit(1)
        manage("seed_db")
    else:
        # Applique les éventuelles migrations en attente
        manage("migrate", "--no-input")


def main():
    ensure_django()
    ensure_assets()
    ensure_database()
    print(f"\nServeur en cours de démarrage sur {URL}")
    print("Comptes de test : admin@mail.com/123, sara@mail.com/xyz, ali@mail.com/abc")
    print("Appuyez sur Ctrl+C pour arrêter le serveur.\n")
    threading.Timer(2.0, lambda: webbrowser.open(URL)).start()
    try:
        manage("runserver", "127.0.0.1:8000")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
