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
cafeteria-backend/
│
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── models/
|   |    ├── __init__.py
|   |    ├── user.py
|   |    ├── category.py
|   |    ├── product.py
|   |    ├── cart.py
|   |    ├── cart_item.py
|   |    ├── order.py
|   |    ├── order_item.py
|   |    └── transaction.py
│   ├── schemas/
|   |   ├── auth_shema.py
|   |   └── category_shema.py
│   ├── routers/
|   |   ├── auth.py
|   |   └── categories.py 
│   ├── services/
|   |   └── category_services.py
│   ├── dependencies/
|   └── scripte/
|       └── create_adm.py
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
├── .env
├── .gitignore
├── requirements.txt
└── README.md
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

Ne jamais publier ce fichier sur GitHub.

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
- Dely Judkerly
- Jane Lauramene

Fall Semester 2026 AUC

Projet universitaire : Cafeteria Management System.

Backend développé avec Python, FastAPI et PostgreSQL.