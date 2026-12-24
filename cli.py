"""Client interactif de l'API Cafeteria. Démarrer Uvicorn avant ce programme."""
import json
from getpass import getpass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"
token = None


def call(method, path, data=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = json.dumps(data).encode("utf-8") if data is not None else None
    request = Request(BASE_URL + path, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=15) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None
    except HTTPError as exc:
        print("Erreur HTTP", exc.code, exc.read().decode("utf-8"))
    except URLError:
        print("API inaccessible. Démarrez Uvicorn sur le port 8000.")
    return None


def display(value):
    if value is not None:
        print(json.dumps(value, ensure_ascii=False, indent=2))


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
    while True:
        print("\n1 Menu produits | 2 Panier | 3 Modifier panier | 4 Commander | 5 Commandes | 6 Transactions | 0 Quitter")
        if user["account_type"] == "ADMIN":
            print("7 Modifier statut | 8 Créditer un solde simulé | 9 Rapports | 10 Catégorie | 11 Produit")
        choice = input("Choix : ").strip()
        try:
            if choice == "0":
                break
            if choice == "1":
                display(call("GET", "/products/"))
            elif choice == "2":
                display(call("GET", "/cart"))
            elif choice == "3":
                product_id = int(input("ID produit : "))
                quantity = int(input("Quantité (0 pour retirer) : "))
                display(call("PUT", "/cart/items/" + str(product_id), {"quantity": quantity}))
            elif choice == "4":
                display(call("POST", "/checkout"))
            elif choice == "5":
                display(call("GET", "/orders"))
            elif choice == "6":
                display(call("GET", "/transactions"))
            elif choice == "7" and user["account_type"] == "ADMIN":
                order_id = int(input("ID commande : "))
                status = input("Nouveau statut (CONFIRMED, PREPARING, READY, COMPLETED) : ").strip().upper()
                display(call("PUT", "/orders/" + str(order_id) + "/status", {"status": status}))
            elif choice == "8" and user["account_type"] == "ADMIN":
                user_id = int(input("ID utilisateur : "))
                amount = input("Montant simulé : ").strip()
                display(call("POST", "/balances/" + str(user_id) + "/credit", {"amount": amount}))
            elif choice == "9" and user["account_type"] == "ADMIN":
                display(call("GET", "/reports"))
            elif choice == "10" and user["account_type"] == "ADMIN":
                display(call("GET", "/categories/"))
                name = input("Nom de la nouvelle catégorie : ").strip()
                display(call("POST", "/categories/", {"category_name": name}))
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

