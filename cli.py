# Client terminal qui échange des données avec l'API de la cafétéria.
"""Client interactif de l'API Cafeteria. Démarrer Uvicorn avant ce programme."""
import json
from getpass import getpass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"
token = None


# Envoie une demande à l'API et affiche un message si elle échoue.
def call(method, path, data=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = json.dumps(data).encode("utf-8") if data is not None else None
    # Prépare la demande HTTP pour l'adresse de l'API.
    request = Request(BASE_URL + path, data=body, headers=headers, method=method)
    try:
        # Attend la réponse de l'API et lit son contenu.
        with urlopen(request, timeout=15) as response:
            # Décode le contenu reçu en texte JSON.
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None
    except HTTPError as exc:
        print("Erreur HTTP", exc.code, exc.read().decode("utf-8"))
    except URLError:
        print("API inaccessible. Démarrez Uvicorn sur le port 8000.")
    return None


# Présente les données JSON reçues sous une forme lisible.
def display(value):
    if value is not None:
        print(json.dumps(value, ensure_ascii=False, indent=2))


# Anime le menu interactif et envoie les choix métier à l'API.
def main():
    global token
    print("Cafétéria scolaire")
    if input("1 Connexion | 2 Inscription : ").strip() == "2":
        first = input("Prénom : ").strip()
        last = input("Nom : ").strip()
        username = input("Nom utilisateur : ").strip()
        password = getpass("Mot de passe : ")
        if not call("POST", "/auth/register", {"first_name": first, "last_name": last,
                                                "username": username, "password": password}):
            return
    username = input("Nom utilisateur : ").strip()
    password = getpass("Mot de passe : ")
    result = call("POST", "/auth/login", {"username": username, "password": password})
    if not result:
        return
    token = result["access_token"]
    user = call("GET", "/auth/me")
    if not user:
        return
    # Répète le menu jusqu'à ce que l'utilisateur quitte.
    while True:
        print("\n1 Menu produits | 2 Panier | 3 Modifier panier | 4 Commander | 5 Commandes | 6 Transactions | 0 Quitter")
        if user["account_type"] == "ADMIN":
            print("7 Modifier statut | 8 Créditer un solde simulé | 9 Rapports | 10 Catégorie | 11 Produit")
        # Lit l'option sélectionnée dans le menu.
        choice = input("Choix : ").strip()
        try:
            if choice == "0":
                break
            # Affiche le catalogue des produits.
            if choice == "1":
                display(call("GET", "/products/"))
            # Affiche le panier courant.
            elif choice == "2":
                display(call("GET", "/cart"))
            # Demande le produit et la quantité à placer dans le panier.
            elif choice == "3":
                product_id = int(input("ID produit : "))
                quantity = int(input("Quantité (0 pour retirer) : "))
                display(call("PUT", "/cart/items/" + str(product_id), {"quantity": quantity}))
            # Demande la validation du panier par le serveur.
            elif choice == "4":
                display(call("POST", "/checkout"))
            # Affiche les commandes accessibles au compte.
            elif choice == "5":
                display(call("GET", "/orders"))
            # Affiche les mouvements de solde.
            elif choice == "6":
                display(call("GET", "/transactions"))
            # Demande le prochain état de la commande.
            elif choice == "7" and user["account_type"] == "ADMIN":
                order_id = int(input("ID commande : "))
                status = input("Nouveau statut (CONFIRMED, PREPARING, READY, COMPLETED) : ").strip().upper()
                display(call("PUT", "/orders/" + str(order_id) + "/status", {"status": status}))
            # Demande un crédit de solde simulé.
            elif choice == "8" and user["account_type"] == "ADMIN":
                user_id = int(input("ID utilisateur : "))
                amount = input("Montant simulé : ").strip()
                display(call("POST", "/balances/" + str(user_id) + "/credit", {"amount": amount}))
            # Affiche les synthèses de gestion.
            elif choice == "9" and user["account_type"] == "ADMIN":
                display(call("GET", "/reports"))
            # Ajoute une catégorie au catalogue.
            elif choice == "10" and user["account_type"] == "ADMIN":
                display(call("GET", "/categories/"))
                name = input("Nom de la nouvelle catégorie : ").strip()
                display(call("POST", "/categories/", {"category_name": name}))
            # Ajoute un produit à une catégorie.
            elif choice == "11" and user["account_type"] == "ADMIN":
                display(call("GET", "/categories/"))
                category = int(input("ID catégorie : "))
                name = input("Nom produit : ").strip()
                price = input("Prix : ").strip()
                quantity = int(input("Stock : "))
                display(call("POST", "/products/", {"category_id": category, "product_name": name,
                                                   "price": price, "quantity": quantity}))
            else:
                print("Choix invalide.")
        except ValueError:
            print("Saisissez un nombre entier pour les identifiants et quantités.")


if __name__ == "__main__":
    main()

