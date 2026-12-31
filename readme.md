# FastAPI + Jinja2 Starter Generator

Un script Python interactif pour générer rapidement la structure complète d'un site web **FastAPI + Jinja2** avec une barre latérale, des menus principaux, des sous-menus dynamiques et une base **SQLite** prête à l'emploi.

Idéal pour démarrer un petit portail, un outil interne ou une plateforme d'exercices sans tout reconfigurer à chaque fois.

## Fonctionnalités

- **Configuration interactive** : choisissez le nom du projet, vos menus principaux et vos sous-menus (avec des valeurs par défaut si vous appuyez sur `Entrée`).
- **Arborescence propre et prête à l'emploi** : séparation claire entre les templates, les fichiers statiques, la base de données et les sous-menus.
- **Navigation dynamique** : génération automatique des routes FastAPI, des templates HTML héritant de `base.html` et de la classe `.active` sur le lien courant.
- **Base de données SQLite incluse** : initialisation automatique au démarrage de l'application via `lifespan`.
- **Lancement rapide (Windows)** : génère un fichier `lancer_app.bat` qui crée le `.venv`, installe les dépendances et lance le serveur.

## Arborescence générée

```text
nom_du_projet/
├── app.py                  # Point d'entrée FastAPI et routes générées
├── requirements.txt        # Dépendances Python
├── .gitignore              # Fichiers ignorés par Git
├── lancer_app.bat          # Script de lancement rapide (Windows)
├── core/
│   ├── __init__.py
│   └── database.py         # Connexion et initialisation SQLite
├── sous_menus/             # Un fichier .py par sous-menu créé
├── static/
│   └── style.css           # Feuille de style (sidebar, cartes, boutons)
├── templates/
│   ├── base.html           # Gabarit principal
│   ├── index.html          # Premier menu principal
│   └── ...                 # Autres pages et sous-menus générés
└── data/
    └── app.db              # Créé automatiquement au premier lancement
```

## Prérequis

- **Python 3.10+**

Aucune bibliothèque externe n'est nécessaire pour exécuter le script générateur (il utilise uniquement la bibliothèque standard Python).

## Utilisation

1. Clonez ou téléchargez ce dépôt.
2. Lancez le script dans le dossier où vous souhaitez créer votre nouveau projet :

```bash
py nouveau_projet.py
```

3. Suivez les instructions dans le terminal (nom du projet, menus, sous-menus).
4. Lancez le projet généré :
   - **Windows :** double-cliquez sur `lancer_app.bat`
   - **Linux / macOS :**
     ```bash
     cd nom_du_projet
     python3 -m venv .venv
     source .venv/bin/activate
     pip install -r requirements.txt
     uvicorn app:app --reload
     ```

Rendez-vous ensuite sur [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Note

Ce projet a été conçu et développé avec l'aide d'une IA comme assistant de réflexion et de nettoyage de code.
## Licence

Ce projet est distribué sous licence MIT.