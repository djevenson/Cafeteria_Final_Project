# Cafeteria Final Project

Application universitaire de gestion d’une cafétéria scolaire, réalisée pour le cours CS 220 à l’American University of the Caribbean. Le projet comprend une API, un site web et une interface de terminal. Les deux interfaces utilisent les mêmes données PostgreSQL.

## Fonctionnement

Un client crée un compte, consulte les produits, remplit son panier et valide une commande. À la validation, le système vérifie le stock et le solde, enregistre la commande, retire les quantités et débite le solde. L’administrateur gère le catalogue, crédite les comptes, fait avancer les commandes et consulte les rapports.

Les montants sont exprimés en gourdes (Gdes). Le paiement en ligne utilise le solde interne du compte. Aucun paiement bancaire externe n’est connecté.

## Fonctionnalités

- **Comptes** - inscription, connexion et distinction entre les rôles CLIENT et ADMIN.
- **Catalogue** - consultation des produits, prix, catégories et stocks. L’API permet de créer, modifier et supprimer des catégories et des produits, selon les références existantes.
- **Images** - l’API permet d’associer une image à un produit. Les fichiers sont conservés dans `uploads/products`.
- **Panier** - ajout, modification et retrait de produits avant validation.
- **Commandes** - validation, historique et suivi des états PENDING, CONFIRMED, PREPARING, READY et COMPLETED.
- **Solde et mouvements** - crédit administratif, débit à la commande et consultation des transactions.
- **Rapports** - synthèse des commandes par jour et des produits les plus commandés.

Le site propose les vues Menu, Mon compte et Commandes. Le terminal propose les actions principales avec des choix numérotés. Certaines opérations de modification ou de suppression sont accessibles par l’API.

## Technologies

| Technologie | Rôle dans le projet |
| --- | --- |
| Python | Règles métier et lanceur du programme |
| FastAPI / Uvicorn | Réception des demandes et exécution du serveur local |
| PostgreSQL | Stockage des comptes, produits, commandes et mouvements |
| SQLAlchemy | Accès aux données PostgreSQL depuis Python |
| Pydantic | Validation des données échangées avec l’API |
| HTML, CSS, JavaScript, Jinja2 | Pages et interactions du site |
| JWT et Passlib | Prise en charge des sessions et des mots de passe |

## Organisation des fichiers

```text
Cafeteria_final_project/
├── app/
│   ├── core/          # Configuration et composants communs
│   ├── models/        # Modèles des tables
│   ├── routers/       # Routes de l’API
│   ├── schemas/       # Formats des données échangées
│   ├── services/      # Opérations métier
│   ├── scripte/       # Création du compte administrateur
│   ├── static/        # CSS, JavaScript et logo
│   └── templates/     # Pages HTML
├── database/          # Connexion et scripts SQL
├── docs/              # Rapport CS 220 et guide pour tous
├── uploads/           # Images des produits
├── cli.py             # Interface terminal
├── main.py            # Application FastAPI
├── run.py             # Menu de démarrage
├── requirements.txt
└── .env.exemple       # Exemple de configuration
```

## Base de données

Les huit tables principales sont `users`, `categories`, `products`, `carts`, `cart_items`, `orders`, `order_items` et `transactions`.

- `database/init.sql` crée les tables et leurs contraintes.
- `database/indexes.sql` ajoute les index complémentaires.
- `database/seed.sql` ajoute les exemples de catégories et de produits.
- `database/business_queries.sql` contient les questions métier en SQL.
- `database/plans.sql` contient des lectures pour observer les plans d’exécution.

Les prix de démonstration sont arrondis à la gourde entière. La base conserve une précision de deux décimales pour les montants. Les nouvelles saisies sont exprimées directement en Gdes.

## Installation sous Windows

### Prérequis

- Python 3.12
- PostgreSQL et ses outils en ligne de commande, dont `psql`
- Le projet présent sur l’ordinateur

### 1. Préparer Python

Depuis PowerShell, ouvrez le dossier du projet, puis lancez les commandes suivantes.

```powershell
cd C:\Users\kerly\Cafeteria_final_project
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Adaptez le chemin si le projet se trouve ailleurs. Si l’environnement existe déjà, activez-le avec `.\venv\Scripts\Activate.ps1`.

### 2. Configurer le projet

Créez `.env` à partir de l’exemple s’il n’existe pas encore.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.exemple .env }
notepad .env
```

Renseignez les paramètres de connexion PostgreSQL et les valeurs demandées par le fichier d’exemple, notamment le nom de la base et les informations du compte administrateur.

### 3. Préparer PostgreSQL

Créez une base dédiée dans PostgreSQL. Les commandes suivantes supposent qu’elle existe déjà et que le compte indiqué peut y créer des tables. Remplacez `NOM_UTILISATEUR` et `NOM_BASE` par vos valeurs.

```powershell
psql -h localhost -U NOM_UTILISATEUR -d NOM_BASE -f database/init.sql
psql -h localhost -U NOM_UTILISATEUR -d NOM_BASE -f database/indexes.sql
psql -h localhost -U NOM_UTILISATEUR -d NOM_BASE -f database/seed.sql
```

Ces scripts sont prévus pour une nouvelle base. Pour une base existante, vérifiez les changements de schéma avant de les appliquer. Si PowerShell ne trouve pas `psql`, utilisez son chemin d’installation PostgreSQL ou ouvrez un terminal où cet outil est disponible.

### 4. Créer le compte administrateur

Après avoir renseigné les valeurs correspondantes dans `.env`, lancez la commande suivante pour créer le compte.

```powershell
python -m app.scripte.create_adm
```

## Démarrage

```powershell
python run.py
```

Choisissez **1** pour le site web, **2** pour le terminal ou **0** pour quitter. Le site est disponible à l’adresse `http://127.0.0.1:8000/site`.

Pour lancer les composants séparément, démarrez le serveur depuis un terminal.

```powershell
python -m uvicorn main:app --reload
```

Dans un second terminal, avec l’environnement Python activé, lancez ensuite le client.

```powershell
python cli.py
```

Le serveur doit rester ouvert pendant l’utilisation du terminal. La documentation interactive de l’API est disponible sur `http://127.0.0.1:8000/docs` et `http://127.0.0.1:8000/redoc`.

## Parcours de démonstration

1. Créez un compte client depuis le site ou le terminal.
2. Connectez-vous comme administrateur et créditez le solde du client.
3. Revenez au compte client, ajoutez des produits au panier et validez la commande.
4. Connectez-vous comme administrateur et faites avancer la commande de PENDING à CONFIRMED, PREPARING, READY puis COMPLETED.

Le solde du compte connecté apparaît dans le bandeau et dans « Mon compte ». Dans le terminal, l’option 8 permet à l’administrateur de créditer un compte.


## État et limites

Le catalogue, les paniers, les commandes, le suivi, les soldes et les rapports sont implémentés. Les tests de service et les observations de plans sont décrits dans le rapport. Un parcours d’annulation ou de remboursement et un paiement bancaire externe ne sont pas disponibles. Les tests de concurrence à grande échelle restent à compléter.

## Équipe

Janvier Djevenson, Cornet Ezna, Dely Judekerly et Dorval Jane Lauramene  
American University of the Caribbean, Fall 2026
