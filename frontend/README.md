# Frontend Cafétéria AUC

Aucune installation (pas de Node.js).

## Lancement
1. Placez le dossier `frontend` à la racine du projet backend.
2. Dans le fichier qui contient `app = FastAPI(...)`, ajoutez :

```python
from fastapi.staticfiles import StaticFiles
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")
```
3. Démarrez le backend depuis la racine du projet, puis ouvrez http://127.0.0.1:8000/app/

Si les images des produits ne s'affichent pas, le backend doit aussi servir leur dossier.

## Hébergement séparé
Mettez l'adresse du backend dans `config.js`, activez le CORS dans FastAPI,
puis lancez `python -m http.server 5500` dans ce dossier.

La devise se règle aussi dans `config.js`.
