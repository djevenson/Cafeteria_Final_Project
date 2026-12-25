# Cafeteria Management System – Backend

## 1. Présentation du projet

**Cafeteria Management System** est un projet de session universitaire réalisé dans le cadre du cours de bases de données.

L'objectif est de concevoir et de développer un système de gestion de cafétéria permettant de gérer les utilisateurs, les catégories, les produits, les paniers, les commandes et les transactions financières.

Le backend est développé avec **Python et FastAPI**, avec **PostgreSQL** comme système de gestion de base de données.

## 2. Technologies utilisées

- **Python** – Langage de programmation
- **FastAPI** – Développement de l'API REST
- **PostgreSQL** – Système de gestion de base de données
- **SQLAlchemy** – ORM pour les interactions avec la base de données
- **Pydantic** – Validation des données
- **JWT** – Authentification
- **Passlib / Bcrypt** – Hachage des mots de passe
- **Uvicorn** – Serveur ASGI

## 3. Structure du projet

```text
cafeteria-backend/
│
├── app/
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   ├── cart_item.py
│   │   ├── order.py
│   │   ├── order_item.py
│   │   ├── transaction.py
│   │   ├── company_account.py
│   │   ├── company_transaction.py
│   │   └── __init__.py
│   │
│   ├── schemas/
│   │
│   ├── routers/
│   │
│   ├── services/
│   │
│   └── dependencies/
│
├── database/
│   ├── connection.py
│   ├── base.py
│   └── init.sql
│
├── uploads/
│   └── products/
│
├── tests/
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 4. Fonctionnalités principales

### Authentification et utilisateurs
- Inscription des utilisateurs.
- Connexion avec authentification JWT.
- Consultation du profil.
- Gestion des rôles CLIENT et ADMIN.
- Activation et désactivation des comptes clients.

### Gestion des catégories
- Création de catégories.
- Consultation des catégories.
- Modification et suppression des catégories.

### Gestion des produits
- Ajout de produits.
- Consultation des produits.
- Modification et suppression des produits.
- Gestion des quantités et des prix.
- Téléversement des images des produits.

### Gestion du panier
- Ajout de produits au panier.
- Modification des quantités.
- Suppression d'un article.
- Calcul du total.
- Vérification de la disponibilité des produits.

### Gestion des commandes
- Création d'une commande.
- Consultation des commandes.
- Modification du statut d'une commande.
- Annulation d'une commande.
- Gestion des remboursements et du stock.

### Gestion des transactions
- Recharge du solde des clients par l'administrateur.
- Historique des transactions.
- Consultation des transactions personnelles.
- Gestion des crédits, débits et remboursements.

### Gestion financière de l'entreprise
- Consultation du solde de l'entreprise.
- Historique des transactions de l'entreprise.
- Enregistrement des paiements des commandes.
- Gestion des remboursements.
- Retraits sur le compte de l'entreprise.

### Tableau de bord
- Consultation du solde de l'entreprise.
- Calcul du total des soldes des clients.
- Calcul de la valeur du stock disponible.
- Affichage d'un indicateur financier global.

## 5. Base de données

La base de données PostgreSQL contient les principales tables suivantes :

| Table | Description |
|---|---|
| users | Informations des utilisateurs |
| categories | Catégories des produits |
| products | Produits de la cafétéria |
| carts | Paniers des clients |
| cart_items | Articles des paniers |
| orders | Commandes |
| order_items | Articles des commandes |
| transactions | Transactions des clients |
| company_accounts | Compte financier de l'entreprise |
| company_transactions | Transactions de l'entreprise |

Le script SQL de création de la base de données se trouve dans `database/init.sql`.

## 6. Installation et configuration

### Prérequis

- Python installé.
- PostgreSQL installé.
- Une base de données PostgreSQL nommée `cafeteria_db`.

### Cloner le projet

```bash
git clone https://github.com/djevenson/Cafeteria_Final_Project
cd cafeteria-backend
```

### Créer un environnement virtuel

```bash
python -m venv venv
```

Activer l'environnement virtuel sous Windows :

```bash
venv\Scripts\activate
```

### Installer les dépendances

```bash
pip install -r requirements.txt
```

### Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet et y configurer les informations de connexion PostgreSQL ainsi que la clé secrète JWT.

Ne jamais partager les identifiants ou les clés secrètes.

### Initialiser la base de données

Exécuter le script `database/init.sql` dans PostgreSQL afin de créer les tables et les contraintes nécessaires.

## 7. Lancer le serveur

Depuis le dossier racine du projet :

```bash
uvicorn app.main:app --reload
```

L'API sera accessible à l'adresse :

```text
http://127.0.0.1:8000
```

## 8. Documentation de l'API

FastAPI génère automatiquement une documentation interactive.

- **Swagger UI :** http://127.0.0.1:8000/docs
- **ReDoc :** http://127.0.0.1:8000/redoc

Ces interfaces permettent de consulter les routes, les paramètres et les schémas de données de l'API.

## 9. Gestion des transactions financières

Le système distingue deux types de soldes :

- **Solde client :** montant disponible sur le compte individuel de chaque client.
- **Solde entreprise :** montant reçu par l'entreprise à travers les commandes.

Lorsqu'une commande est créée, le montant est débité du client et ajouté au compte de l'entreprise.

Lorsqu'une commande est annulée, le montant est remboursé au client et déduit du compte de l'entreprise.

Les opérations financières liées à une commande sont exécutées dans une même transaction de base de données afin de préserver la cohérence des données.

## 10. Tests

Les fonctionnalités du backend doivent être vérifiées avant la validation finale du projet.

Les tests portent notamment sur :

- L'authentification et les autorisations.
- Les opérations CRUD.
- La gestion du panier.
- La création et l'annulation des commandes.
- Les mouvements de soldes.
- Les remboursements.
- Les transactions du compte entreprise.
- Les validations et la gestion des erreurs.

## 11. Contexte académique

Ce système est développé dans le cadre d'un projet de session universitaire. Il a pour objectif de mettre en pratique les notions de conception de bases de données, de relations entre les tables, de contraintes d'intégrité, de transactions SQL et de développement d'une API REST.

## 12. Auteur
- Janvier Djevenson
- Cornet Ezna
- Dely Judekerly
- Jane Lauramene

Fall Semester 2026 AUC

Projet universitaire : Cafeteria Management System.

Backend développé avec Python, FastAPI et PostgreSQL.

**Projet académique – Cafeteria Management System.**