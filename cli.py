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


from decimal import Decimal, InvalidOperation
import os
import shutil
import sys

# Les couleurs ANSI sont utilisées uniquement dans un terminal interactif.
COLOR = sys.stdout.isatty() and 'NO_COLOR' not in os.environ
BLUE = '\033[94m' if COLOR else ''
CYAN = '\033[96m' if COLOR else ''
GREEN = '\033[92m' if COLOR else ''
RED = '\033[91m' if COLOR else ''
BOLD = '\033[1m' if COLOR else ''
RESET = '\033[0m' if COLOR else ''

def money(value):
    """Affiche les gourdes sans décimales lorsque le montant est entier."""
    try:
        amount = Decimal(str(value))
        digits = 0 if amount == amount.to_integral_value() else 2
        return f'{amount:,.{digits}f}'.replace(',', ' ').replace('.', ',') + ' Gdes'
    except (InvalidOperation, ValueError, TypeError):
        return str(value)

def width():
    """Adapte la largeur des tableaux à la fenêtre du terminal."""
    return max(32, min(shutil.get_terminal_size((80, 24)).columns - 2, 94))

def clear_screen():
    """Efface l’écran uniquement si la sortie est un terminal."""
    if sys.stdout.isatty() and os.environ.get('TERM') != 'dumb':
        print('\033[2J\033[H', end='', flush=True)

def heading(title):
    print('\n' + BLUE + BOLD + title + RESET)
    print(BLUE + '-' * width() + RESET)

def table(headers, rows):
    """Affiche un tableau compact dont les colonnes tiennent dans le terminal."""
    rows = [[str(cell).replace('\n', ' ') for cell in row] for row in rows]
    if not rows:
        print('Aucune donnée à afficher.')
        return
    sizes = [max(len(str(header)), max(len(row[i]) for row in rows)) for i, header in enumerate(headers)]
    available = width() - 3 * (len(headers) - 1)
    while sum(sizes) > available and max(sizes) > 4:
        i = max(range(len(sizes)), key=lambda n: sizes[n])
        sizes[i] -= 1
    def line(cells):
        parts = []
        for cell, size in zip(cells, sizes):
            s = str(cell)
            if len(s) > size:
                s = s[:max(0, size - 1)] + '…'
            parts.append(s.ljust(size))
        return ' | '.join(parts)
    print(CYAN + BOLD + line(headers) + RESET)
    print('-+-'.join('-' * n for n in sizes))
    for row in rows:
        print(line(row))

def dashboard(user=None):
    """Affiche le bandeau et le menu adapté au rôle courant."""
    clear_screen()
    print(BLUE + BOLD + '=' * width() + RESET)
    print(BLUE + BOLD + '  CAFÉTÉRIA SCOLAIRE' + RESET)
    print(BLUE + '=' * width() + RESET)
    if not user:
        return
    print('  ' + CYAN + str(user.get('first_name', 'Utilisateur')) + RESET +
          '  |  ' + str(user.get('account_type', '')) + '  |  Solde : ' + money(user.get('balance', 0)))
    heading('Navigation')
    print('  1  Menu produits       2  Mon panier')
    print('  3  Modifier panier     4  Commander')
    print('  5  Commandes           6  Transactions')
    if user.get('account_type') == 'ADMIN':
        print(CYAN + '\n  Administration' + RESET)
        print('  7  Statut commande     8  Créditer un solde')
        print('  9  Rapports           10  Catégories')
        print(' 11  Ajouter un produit')
    print('\n  0  Quitter')

def display(value):
    """Présente les réponses métier sous forme de tableaux lisibles."""
    if value is None:
        return
    if isinstance(value, list):
        if not value:
            print('Aucune donnée à afficher.')
        elif 'product_name' in value[0] and 'price' in value[0]:
            table(['ID', 'Produit', 'Prix', 'Stock'],
                  [(p['product_id'], p['product_name'], money(p['price']), p['quantity']) for p in value])
        elif 'order_id' in value[0] and 'total' in value[0]:
            table(['Commande', 'Statut', 'Total'],
                  [(o['order_id'], o['status'], money(o['total'])) for o in value])
        elif 'type' in value[0] and 'amount' in value[0]:
            table(['ID', 'Type', 'Montant'],
                  [(t.get('transaction_id', ''), t['type'], money(t['amount'])) for t in value])
        elif 'category_name' in value[0]:
            table(['ID', 'Catégorie'], [(c['category_id'], c['category_name']) for c in value])
        else:
            for item in value:
                print(item)
    elif isinstance(value, dict) and 'items' in value and 'total' in value:
        table(['ID', 'Produit', 'Quantité', 'Sous-total'],
              [(i.get('product_id', ''), i.get('name', ''), i['quantity'], money(i['subtotal'])) for i in value['items']])
        print(GREEN + BOLD + 'Total : ' + money(value['total']) + RESET)
    elif isinstance(value, dict) and 'order_id' in value:
        print(GREEN + 'Commande #' + str(value['order_id']) + RESET + '  |  ' +
              str(value.get('status', '')) + '  |  ' + money(value.get('total', 0)))
    elif isinstance(value, dict) and 'balance' in value:
        print(GREEN + 'Solde : ' + money(value['balance']) + RESET)
    elif isinstance(value, dict) and 'daily' in value:
        heading('Commandes par jour')
        table(['Jour', 'Commandes', 'Total'], [(r['day'], r['orders'], money(r['total'])) for r in value['daily']])
        heading('Produits populaires')
        table(['Produit', 'Quantité'], [(r['name'], r['quantity']) for r in value['popular']])
    else:
        for key, item in value.items() if isinstance(value, dict) else [('Résultat', value)]:
            print(f'{key} : {item}')

def run_menu(user):
    """Exécute les choix existants et revient au tableau de bord après chaque action."""
    while True:
        dashboard(user)
        choice = input(CYAN + 'Votre choix > ' + RESET).strip()
        if choice == '0':
            print('À bientôt !')
            return
        heading('Résultat')
        try:
            if choice == '1':
                heading('Menu produits')
                display(call('GET', '/products/'))
            elif choice == '2':
                heading('Mon panier')
                display(call('GET', '/cart'))
            elif choice == '3':
                heading('Modifier le panier')
                display(call('GET', '/products/'))
                product_id = int(input('ID produit : '))
                quantity = int(input('Quantité (0 pour retirer) : '))
                display(call('PUT', '/cart/items/' + str(product_id), {'quantity': quantity}))
            elif choice == '4':
                heading('Valider la commande')
                cart = call('GET', '/cart')
                if cart:
                    display(cart)
                    if cart['items'] and input('Confirmer ? (o/n) : ').strip().lower() == 'o':
                        result = call('POST', '/checkout')
                        display(result)
                        if result and 'balance' in result:
                            user['balance'] = result['balance']
                    else:
                        print('Commande non validée.')
            elif choice == '5':
                heading('Mes commandes')
                display(call('GET', '/orders'))
            elif choice == '6':
                heading('Transactions')
                display(call('GET', '/transactions'))
            elif user.get('account_type') == 'ADMIN' and choice == '7':
                order_id = int(input('ID commande : '))
                status = input('Statut (CONFIRMED, PREPARING, READY, COMPLETED) : ').strip().upper()
                display(call('PUT', '/orders/' + str(order_id) + '/status', {'status': status}))
            elif user.get('account_type') == 'ADMIN' and choice == '8':
                user_id = int(input('ID utilisateur : '))
                amount = input('Montant (Gdes) : ').strip()
                display(call('POST', '/balances/' + str(user_id) + '/credit', {'amount': amount}))
            elif user.get('account_type') == 'ADMIN' and choice == '9':
                display(call('GET', '/reports'))
            elif user.get('account_type') == 'ADMIN' and choice == '10':
                display(call('GET', '/categories/'))
                name = input('Nouvelle catégorie : ').strip()
                display(call('POST', '/categories/', {'category_name': name}))
            elif user.get('account_type') == 'ADMIN' and choice == '11':
                display(call('GET', '/categories/'))
                category = int(input('ID catégorie : '))
                name = input('Nom produit : ').strip()
                price = input('Prix (Gdes) : ').strip()
                quantity = int(input('Stock : '))
                display(call('POST', '/products/', {'category_id': category, 'product_name': name,
                                                    'price': price, 'quantity': quantity}))
            else:
                print(RED + 'Choix invalide.' + RESET)
        except ValueError:
            print(RED + 'Saisissez un nombre entier pour les identifiants et quantités.' + RESET)
        input('\nEntrée pour revenir au menu…')


# Anime le menu interactif et envoie les choix métier à l'API.
def main():
    global token
    dashboard()
    heading("Bienvenue")
    print("  1  Connexion\n  2  Inscription")
    if input("Votre choix > ").strip() == "2":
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
    run_menu(user)

if __name__ == '__main__':
    main()
