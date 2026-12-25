# Lance le site ou le client terminal depuis la racine du projet.
"""Choisir l'interface de la cafétéria depuis le terminal."""
import subprocess
import socket
import sys
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASE_URL = "http://127.0.0.1:8000"


# Attend que le serveur local réponde avant d'ouvrir une interface.
def wait_for_api(server):
    # Répète la demande jusqu'à ce que l'API soit prête.
    for _ in range(60):
        if server.poll() is not None:
            return False
        try:
            with urlopen(BASE_URL + "/health", timeout=1) as response:
                if response.status == 200:
                    return True
        except (URLError, TimeoutError):
            pass
        time.sleep(0.5)
    return False


# Démarre le serveur puis lance le site ou le client terminal choisi.
def launch(choice):
    # Vérifie que ce programme peut utiliser le port du serveur local.
    # Vérifie que le port local prévu est disponible avant le lancement.
    with socket.socket() as port:
        try:
            port.bind(("127.0.0.1", 8000))
        except OSError:
            print("Le port 8000 est déjà utilisé. Arrêtez l'autre serveur puis réessayez.")
            return
    # Construit la commande qui lance Uvicorn avec le Python courant.
    command = [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"]
    # Démarre le serveur dans un processus séparé.
    if choice == "2":
        command.append("--no-access-log")  # Garde le terminal lisible en mode CLI.
    server = subprocess.Popen(command, cwd=ROOT)
    try:
        # Attend le démarrage du serveur avant d'utiliser l'interface.
        if not wait_for_api(server):
            print("Le serveur n'a pas démarré. Vérifiez la configuration et le port 8000.")
            return
        # Ouvre le navigateur pour le site ou lance la CLI dans le terminal.
        if choice == "1":
            print("Site disponible sur " + BASE_URL + "/site")
            webbrowser.open(BASE_URL + "/site")
            server.wait()
        else:
            # Exécute la CLI avec le Python de l'environnement courant.
            subprocess.run([sys.executable, "cli.py"], cwd=ROOT, check=False)
    except KeyboardInterrupt:
        print("\nArrêt du programme.")
    # Arrête le serveur démarré par ce lanceur lorsque l'utilisateur quitte.
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait()


# Affiche le choix entre le site web, la CLI et la sortie.
def main():
    while True:
        print("\n=== Cafétéria scolaire ===")
        print("1. Site web\n2. Application terminal\n0. Quitter")
        # Lit le choix de l'utilisateur dans le menu de lancement.
        choice = input("Votre choix : ").strip()
        if choice == "0":
            return
        if choice in {"1", "2"}:
            launch(choice)
        else:
            print("Choisissez 1, 2 ou 0.")


if __name__ == "__main__":
    main()

