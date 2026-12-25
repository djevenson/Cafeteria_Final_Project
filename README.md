# Cafeteria_Final_Project


# Cafeteria Management System  Backend

## 1. Description

Cafeteria Management System est une application de gestion de cafétéria destinée à faciliter la gestion des utilisateurs, des catégories, des produits, des paniers, des commandes et des transactions.

Ce dépôt contient la partie Backend de l'application, développée avec **Python, FastAPI et PostgreSQL**.

## 2. Technologies utilisées

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy ORM
- Pydantic
- JWT (JSON Web Token)
- Passlib / Bcrypt
- Uvicorn

## 3. Architecture du projet

```text
Cafeteria_final_project/
├── app/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── security.py
│   ├── dependencies/
│   │   └── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── cart_item.py
│   │   ├── cart.py
│   │   ├── category.py
│   │   ├── order_item.py
│   │   ├── order.py
│   │   ├── product.py
│   │   ├── transaction.py
│   │   └── user.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── categories.py
│   │   ├── operations.py
│   │   └── products.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth_shema.py
│   │   ├── category_shema.py
│   │   └── product_shema.py
│   ├── scripte/
│   │   └── create_adm.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── category_service.py
│   │   ├── operations_service.py
│   │   └── product_service.py
│   ├── static/
│   │   ├── auc-logo.png
│   │   ├── site.js
│   │   └── style.css
│   ├── templates/
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── manage_products.html
│   │   ├── menu.html
│   │   ├── orders.html
│   │   └── reports.html
│   └── __init__.py
├── database/
│   ├── base.py
│   ├── business_queries.sql
│   ├── connection.py
│   ├── indexes.sql
│   ├── init.sql
│   ├── plans.sql
│   └── seed.sql
├── docs/
│   ├── Guide_cafeteria_pour_tous.md
│   ├── Guide_cafeteria_pour_tous.pdf
│   ├── Rapport_technique_CS220.md
│   └── Rapport_technique_CS220.pdf
├── .env
├── .env.exemple
├── .gitignore
├── cli.py
├── main.py
├── README.md
├── requirements.txt
└── run.py
```

## 4. Fonctionnalités développées

### Authentification et utilisateurs
- Inscription des utilisateurs.
- Connexion des utilisateurs.
- Authentification avec JWT.
- Hachage des mots de passe.
- Vérification de l'identité de l'utilisateur connecté.

### Gestion des catégories
- Création de catégories.
- Consultation de toutes les catégories.
- Consultation d'une catégorie par son identifiant.
- Modification des catégories.
- Suppression des catégories.
- Protection des opérations administratives par rôle ADMIN.
- Gestion des doublons et des erreurs de suppression.

## 5. Base de données

Le projet utilise PostgreSQL.

La base de données est composée de huit tables principales :

1. `users`
2. `categories`
3. `products`
4. `carts`
5. `cart_items`
6. `orders`
7. `order_items`
8. `transactions`

Les relations entre les tables sont gérées avec SQLAlchemy ORM.

Le fichier `database/init.sql` contient le script de création des tables et de leurs contraintes.

## 6. Installation

### Prérequis
- Python 3.12
- PostgreSQL
- Git

### Cloner le projet

```bash
git clone https://github.com/djevenson/Cafeteria_Final_Project
cd Cafeteria_Final_Project
```

### Créer un environnement virtuel

```bash
python -m venv venv
```

Activer l'environnement :

Windows PowerShell :

```powershell
.\venv\Scripts\Activate.ps1
```

### Installer les dépendances

```bash
pip install -r requirements.txt
```

## 7. Configuration

Créer un fichier `.env` à la racine du projet.

Il doit contenir les paramètres de connexion PostgreSQL, la clé secrète JWT et les identifiants administrateur.

## 8. Lancement du serveur

```bash
uvicorn app.main:app --reload
```

Le serveur sera accessible à l'adresse :

`http://127.0.0.1:8000`

## 9. Documentation de l'API

FastAPI génère automatiquement une documentation interactive.

Swagger UI :

`http://127.0.0.1:8000/docs`

ReDoc :

`http://127.0.0.1:8000/redoc`

## 10. Sécurité

- Les mots de passe sont stockés sous forme de hash.
- Les routes protégées utilisent JWT.
- Les opérations administratives sont réservées aux utilisateurs ADMIN.
- Les informations sensibles sont stockées dans les variables d'environnement.

## 11. État du développement

**Développé :**
- Configuration initiale du Backend.
- Connexion PostgreSQL avec SQLAlchemy.
- Modèles des huit tables.
- Authentification et connexion des utilisateurs.
- Gestion des catégories (CRUD).
- Gestion des produits.
- Gestion des images des produits.

**À développer :**
- Gestion des paniers.
- Gestion des commandes.
- Gestion des transactions et des soldes.
- Tests complets de l'application.

## 12. Auteur
- Janvier Djevenson
- Cornet Ezna
- Dely Judekerly
- Jane Lauramene

Fall Semester 2026 AUC

Projet universitaire : Cafeteria Management System.

Backend développé avec Python, FastAPI et PostgreSQL.
