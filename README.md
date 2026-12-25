# Cafeteria Final Project

Application de cafétéria scolaire avec une API FastAPI, PostgreSQL, un site et une interface de terminal. Les deux interfaces utilisent les mêmes données.

## Fonctionnement

Un client crée un compte, consulte les produits, remplit son panier et valide une commande avec son solde. La validation enregistre les lignes, retire le stock et débite le solde. Un administrateur gère les catégories et produits, crédite les soldes, fait avancer les commandes et consulte les rapports.

Le paiement en ligne utilise le solde du compte. Le projet ne réalise aucun paiement bancaire. Les remboursements et annulations restent à développer.

## Installation sous Windows

Installez Python 3.12 et PostgreSQL. Dans PowerShell, depuis la racine du projet :

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    if (!(Test-Path .env)) { Copy-Item .env.exemple .env }
    notepad .env

Renseignez les valeurs de configuration indiquées dans .env.exemple. Créez une base PostgreSQL dédiée et utilisez son nom dans DB_NAME. Les commandes suivantes supposent que la base et le compte PostgreSQL sont déjà créés et que ce compte possède les droits sur la base.

    psql -h localhost -U NOM_UTILISATEUR -d NOM_BASE -f database/init.sql
    psql -h localhost -U NOM_UTILISATEUR -d NOM_BASE -f database/indexes.sql
    psql -h localhost -U NOM_UTILISATEUR -d NOM_BASE -f database/seed.sql

Remplacez NOM_UTILISATEUR et NOM_BASE par vos valeurs. Le script seed.sql ajoute des produits fictifs. Créez ensuite le compte administrateur avec les valeurs configurées.

    python -m app.scripte.create_adm

## Démarrage

    python run.py

Choisissez 1 pour le site, 2 pour la CLI ou 0 pour quitter. Le lanceur démarre FastAPI sur le port 8000. En mode web, il ouvre http://127.0.0.1:8000/site. Arrêtez le serveur avec Ctrl+C pour revenir au menu.

Vous pouvez aussi démarrer le serveur directement.

    python -m uvicorn main:app --reload

Dans un second terminal, après activation de l'environnement :

    python cli.py

La documentation de l'API est disponible sur http://127.0.0.1:8000/docs. Le serveur doit rester démarré pendant l'utilisation de la CLI.

## Fichiers

- main.py assemble les routes et sert les modèles HTML.
- app/templates contient les pages HTML et app/static le style et le JavaScript.
- app/routers contient les routes et app/services les opérations métier.
- app/models contient les modèles SQLAlchemy.
- database/init.sql crée les tables, indexes.sql ajoute les index et seed.sql fournit les exemples.
- database/business_queries.sql contient les requêtes métier et plans.sql les commandes d'analyse des plans.
- cli.py propose le client terminal. run.py lance le menu de démarrage.

## Parcours de démonstration

1. Créez un compte client depuis le site ou la CLI.
2. Connectez-vous comme administrateur et créditez le solde de ce client.
3. Avec le compte client, ajoutez des produits au panier et validez la commande.
4. Avec le compte administrateur, faites avancer la commande de PENDING à CONFIRMED, PREPARING, READY puis COMPLETED.

Les scripts SQL d'initialisation sont prévus pour une base neuve. Pour une base existante, examinez les changements de schéma avant de les appliquer.

## Équipe

Janvier Djevenson, Cornet Ezna, Dely Judkerly et Jane Lauramene

Fall Semester 2026 AUC




## Monnaie du catalogue

Les prix, soldes et montants saisissables sont exprimés en gourdes (Gdes / HTG).
Les prix de démonstration ont été convertis au taux de référence BRH du
24 décembre 2026 (1 USD = 130,8138 Gdes), puis arrondis à la gourde entière.
PostgreSQL conserve une précision de deux décimales pour les montants.
Aucune conversion automatique n’est effectuée.
Les nouvelles saisies administrateur doivent être faites directement en Gdes.

## Paiement en ligne

La commande débite le solde du compte. Un administrateur peut créditer ce solde. Aucun paiement bancaire externe n’est connecté.

## Documentation CS 220

- [Rapport technique en PDF](docs/Rapport_technique_CS220.pdf) - conception, règles métier, ERD, schéma relationnel, normalisation, requêtes, plans, transactions et tests.
- [Version modifiable du rapport](docs/Rapport_technique_CS220.md) - source Markdown à adapter avant remise.

Le dictionnaire des données figure en annexes du rapport. Les plans et tests
observés sont datés dans le document. Les essais non réalisés y sont indiqués.

## Précisions d’utilisation

- Le solde apparaît après connexion, dans le bandeau et dans « Mon compte ».
- Pour payer une commande, le compte doit disposer d’un solde suffisant.
- Un administrateur peut créditer le solde depuis son compte ou avec l’option 8 du CLI.
- Les options 1 à 6 du CLI donnent accès au catalogue, au panier, aux commandes et aux mouvements. Les options 7 à 11 apparaissent pour ADMIN.
- Le paiement utilise le solde interne. Aucun service bancaire externe n’est connecté.

## Guide pour tous

[Guide de fonctionnement en français simple](docs/Guide_cafeteria_pour_tous.pdf)

[Version modifiable](docs/Guide_cafeteria_pour_tous.md)
