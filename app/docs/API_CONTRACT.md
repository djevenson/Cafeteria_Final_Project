# Cafeteria API | Contrat d'intégration frontend

> **Version de travail : V1**  
> Source : endpoints visibles dans Swagger UI et règles métier définies pour Cafeteria.  
> **À valider** : champs exacts, codes d'erreur et noms des routes auprès du fichier `/openapi.json` exporté depuis le backend. Ce document n'est pas une preuve de tests réussis.

## 1. Démarrage

- **Base URL en développement :** `http://127.0.0.1:8000` (accessible seulement depuis le PC hébergeant le backend).
- **Swagger :** `/docs`
- **OpenAPI JSON :** `/openapi.json`
- **Format :** JSON, sauf upload d'image en `multipart/form-data`.
- **Authentification :** `Authorization: Bearer <access_token>` sur les routes protégées.
- **Rôles :** `CLIENT` et `ADMIN`.
- **Montants :** valeurs décimales, souvent sérialisées en chaînes (ex. `"150.00"`). Ne pas utiliser `float` pour des calculs financiers critiques.

### Réponses et erreurs communes

| Code | Interprétation frontend |
|---|---|
| 200 | Succès de lecture / modification |
| 201 | Ressource créée |
| 204 | Suppression réussie, réponse vide |
| 400 | Règle métier non respectée |
| 401 | Token absent/invalide ou identifiants incorrects |
| 403 | Permission insuffisante / compte désactivé selon endpoint |
| 404 | Ressource introuvable ou non accessible |
| 409 | Conflit, doublon ou opération déjà effectuée |
| 422 | Validation des données échouée |
| 500 | Erreur serveur ; ne pas afficher la trace technique |

FastAPI retourne généralement les erreurs sous la forme `{ "detail": "..." }`, ou une liste de détails de validation pour HTTP 422.

## 2. Inventaire des endpoints

> Les chemins ci-dessous correspondent aux routes vues dans Swagger. Les règles d'accès indiquées viennent de la conception du projet et doivent être confirmées dans les dépendances effectives.

| Module | Méthode | Chemin | Accès attendu | Usage frontend |
|---|---|---|---|---|
| Authentication | POST | `/auth/register` | Public | Inscription |
| Authentication | POST | `/auth/login` | Public | Connexion et JWT |
| Authentication | GET | `/auth/me` | Connecté | Profil courant |
| Users | GET | `/users/` | ADMIN | Liste des clients, sans balance |
| Users | PATCH | `/users/{user_id}/activate` | ADMIN | Activer un client |
| Users | PATCH | `/users/{user_id}/deactivate` | ADMIN | Désactiver un client |
| Categories | GET | `/categories/` | Public | Liste |
| Categories | POST | `/categories/` | ADMIN | Créer |
| Categories | GET | `/categories/{category_id}` | Public | Détail |
| Categories | PUT | `/categories/{category_id}` | ADMIN | Modifier |
| Categories | DELETE | `/categories/{category_id}` | ADMIN | Supprimer |
| Products | GET | `/products/` | Public | Catalogue |
| Products | POST | `/products/` | ADMIN | Créer |
| Products | GET | `/products/{product_id}` | Public | Détail |
| Products | PUT | `/products/{product_id}` | ADMIN | Modifier |
| Products | DELETE | `/products/{product_id}` | ADMIN | Supprimer |
| Products | POST | `/products/{product_id}/image` | ADMIN (à confirmer) | Téléverser une photo |
| Cart | GET | `/cart/active` | Connecté | Panier actif |
| Cart | POST | `/cart/items` | Connecté | Ajouter un produit |
| Cart | PUT | `/cart/{cart_id}/items/{cart_item_id}` | Propriétaire | Modifier quantité |
| Cart | DELETE | `/cart/{cart_id}/items/{cart_item_id}` | Propriétaire | Retirer article |
| Cart | DELETE | `/cart/{cart_id}/items` | Propriétaire | Vider panier |
| Cart | GET | `/cart/{cart_id}/total` | Propriétaire | Total panier |
| Cart | GET | `/cart/{cart_id}` | Propriétaire | Détail panier |
| Orders | POST | `/orders/` | Connecté | Passer commande |
| Orders | GET | `/orders/` | Connecté | Historique ; ADMIN voit toutes |
| Orders | GET | `/orders/{order_id}` | Propriétaire ou ADMIN | Détail |
| Orders | PATCH | `/orders/{order_id}/status` | ADMIN | Avancer statut |
| Orders | PATCH | `/orders/{order_id}/cancel` | Propriétaire ou ADMIN | Annuler |
| Transactions | POST | `/transactions/recharge` | ADMIN | Recharger portefeuille |
| Transactions | GET | `/transactions/` | ADMIN | Historique global |
| Transactions | GET | `/transactions/my-transactions` | Connecté | Mon historique |
| Transactions | GET | `/transactions/user/{user_id}` | ADMIN | Historique client |
| Transactions | GET | `/transactions/{transaction_id}` | Propriétaire ou ADMIN | Détail |
| Company Finance | GET | `/company-finance/balance` | ADMIN | Solde entreprise |
| Company Finance | GET | `/company-finance/transactions` | ADMIN | Historique entreprise |
| Company Finance | POST | `/company-finance/cash-out` | ADMIN | Retrait |
| General | GET | `/` | Public | Bienvenue |
| General | GET | `/health` | Public | Santé du serveur (pas nécessairement DB) |

**Note sur Cart :** Swagger peut afficher un groupe `/carts` tout en exposant des chemins réels `/cart/...`. Toujours utiliser le chemin indiqué dans OpenAPI, pas le nom du groupe.

## 3. Contrats de requêtes et réponses connus

### Authentication

**POST `/auth/register`**
```json
{"first_name":"Jean","last_name":"Pierre","username":"jean123","password":"mot-de-passe-de-test"}
```
Succès attendu : HTTP 201, objet utilisateur sans `password_hash`.

**POST `/auth/login`**
```json
{"username":"jean123","password":"mot-de-passe-de-test"}
```
Réponse :
```json
{"access_token":"<jwt>","token_type":"bearer"}
```

**GET `/auth/me`** : Bearer requis. Renvoie notamment `user_id`, `first_name`, `last_name`, `username`, `balance`, `account_type`, `is_active`, `created_at`.

### Users

**GET `/users/`** : ADMIN uniquement ; exclut les comptes `ADMIN` et ne doit renvoyer ni `balance` ni `password_hash`.

Format prévu après modification du schéma :
```json
{"users":[{"user_id":2,"first_name":"Jean","last_name":"Pierre","username":"jean123","account_type":"CLIENT","is_active":true,"created_at":"2026-12-23T10:30:00"}],"total_users":1}
```
**À confirmer :** la version réellement déployée expose-t-elle `UsersResponse` ou une liste directe ?

**PATCH `/users/{user_id}/activate`** : active uniquement un `CLIENT` ; retourne `UserResponse` (qui peut contenir `balance`). 404 si absent, 400 si compte ADMIN, 403 si non ADMIN.

**PATCH `/users/{user_id}/deactivate`** : même contrat, avec `is_active=false`.

### Categories

**POST `/categories/`**, **PUT `/categories/{category_id}`** :
```json
{"category_name":"Boissons","description":"Café, jus et thé"}
```
Réponse type :
```json
{"category_id":1,"category_name":"Boissons","description":"Café, jus et thé"}
```
GET liste renvoie une liste de catégories ; GET détail renvoie un objet. DELETE renvoie normalement HTTP 204.

### Products

**POST `/products/`**, **PUT `/products/{product_id}`** : champs attendus du schéma produit :
```json
{"category_id":1,"product_name":"Café","description":"Café chaud","price":"50.00","quantity":10,"is_available":true}
```
Réponse produit : `product_id`, `category_id`, `product_name`, `description`, `image_url`, `price`, `quantity`, `is_available`, `created_at`.

**POST `/products/{product_id}/image`** : formulaire de fichier. **À vérifier dans `/openapi.json`** : nom exact du champ de fichier, formats et taille autorisés, format de réponse.

### Cart

Le `user_id` est toujours dérivé du JWT, jamais fourni librement par le frontend.

**POST `/cart/items`** : `product_id` et `quantity` (défaut 1). **À confirmer dans OpenAPI** : corps JSON exact (`AddCartItemRequest`).

**PUT `/cart/{cart_id}/items/{cart_item_id}`** : quantité strictement positive. **À confirmer** : champ JSON exact (`UpdateCartItemRequest`).

Réponse panier prévue : `cart_id`, `user_id`, `status`, `created_at`, `updated_at`, `items`, `unavailable_items`, `has_unavailable_items`, `total`.

Chaque article disponible expose `cart_item_id`, `product_id`, `product_name`, `quantity`, `unit_price`, `subtotal`.

Un article indisponible doit être signalé et exclu du total. Le frontend doit demander sa suppression ou sa correction avant commande.

**GET `/cart/{cart_id}/total`** : `cart_id`, `total`, `item_count`.

### Orders

**POST `/orders/`** :
```json
{"cart_id":1}
```
Le backend calcule le prix, contrôle le stock et le solde, débite le client, crédite l'entreprise et crée la commande dans une transaction atomique. Succès : HTTP 201.

Réponse : `order_id`, `user_id`, `cart_id`, `total`, `status`, `created_at`, `items` (chaque item : `order_item_id`, `product_id`, `product_name`, `unit_price`, `quantity`, `subtotal`).

**GET `/orders/`** : paramètres `skip` (>=0), `limit` (1..100). Historique trié du plus récent au plus ancien. ADMIN peut voir toutes les commandes.

**PATCH `/orders/{order_id}/status`** :
```json
{"status":"CONFIRMED"}
```
Transitions : PENDING→CONFIRMED ; CONFIRMED→PREPARING ; PREPARING→READY ; READY→COMPLETED. Annulation via route dédiée. ADMIN uniquement.

**PATCH `/orders/{order_id}/cancel`** : client seulement si PENDING ; ADMIN si PENDING ou CONFIRMED (règle actuelle). Remboursement et restitution de stock atomiques ; refus si déjà annulée.

### Transactions client

**POST `/transactions/recharge`** : ADMIN, corps :
```json
{"user_id":2,"amount":"200.00"}
```
Le backend fixe les soldes avant/après, le type CREDIT, le statut SUCCESS et la référence.

Historique : champs `transaction_id`, `user_id`, `order_id`, `transaction_type`, `amount`, `balance_before`, `balance_after`, `status`, `reference`, `created_at`.

**GET `/transactions/my-transactions`** : seulement son historique ; **GET `/transactions/user/{user_id}`** et **GET `/transactions/`** : ADMIN. Pagination à confirmer dans OpenAPI.

### Company Finance

**GET `/company-finance/balance`** :
```json
{"company_account_id":1,"balance":"500.00","updated_at":"2026-12-23T10:00:00"}
```

**GET `/company-finance/transactions?skip=0&limit=20`** :
```json
{"transactions":[],"total_transactions":0,"skip":0,"limit":20}
```
Chaque transaction peut inclure : `company_transaction_id`, `company_account_id`, `order_id`, `transaction_type`, `amount`, `balance_before`, `balance_after`, `description`, `reference`, `created_at`.

**POST `/company-finance/cash-out`** : ADMIN ; HTTP 201 :
```json
{"amount":"100.00","description":"Retrait de caisse"}
```
Réponse : `CompanyTransactionResponse`. Solde entreprise suffisant obligatoire.

## 4. Recommandations d'intégration frontend

1. Centraliser `baseURL` et l'ajout du token Bearer dans le client HTTP.
2. Traiter 401 en redirigeant vers la connexion ; 403 en affichant un accès interdit.
3. Afficher les messages `detail` sans exposer de traces techniques.
4. Utiliser les schémas OpenAPI pour générer des types TypeScript (et ne pas deviner les champs).
5. Ne jamais envoyer `user_id`, `total`, `balance_before`, `balance_after` ou `status` pour créer une commande ; seul `cart_id` est requis.
6. Recharger les données après toute mutation et désactiver le bouton pendant l'envoi pour éviter les doubles clics.
7. Ne pas considérer un panier comme une réservation de stock ; le backend revérifie lors de la commande.
8. Les exemples de données dans ce document sont fictifs, pas des valeurs provenant de la base.

## 5. Checklist de validation avant partage

- [ ] Exporter `/openapi.json` depuis la version backend destinée au frontend.
- [ ] Vérifier les vrais préfixes et routes dans OpenAPI.
- [ ] Vérifier les schémas `AddCartItemRequest`, `UpdateCartItemRequest`, et l'upload d'image.
- [ ] Vérifier que `GET /users/` renvoie bien `users` + `total_users`.
- [ ] Tester chaque endpoint en CLIENT, ADMIN et sans token.
- [ ] Confirmer les codes HTTP d'erreur et les messages.
- [ ] Confirmer l'intégration atomique du compte entreprise dans Orders.
- [ ] Publier une URL de test accessible à l'équipe (localhost ne l'est pas).
