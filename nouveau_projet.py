from pathlib import Path
import os
import re
import subprocess
import unicodedata

# Script pour générer un site en Python , fastAPI ,jinja2 avec menus et sous menus . Par exemple une plateforme d'étude avec générations d'exercices

# Dossier parent où seront créés tes projets / à modifier si necessaire
#DOSSIER_RACINE = Path(r"C:\Visual_Studio")
DOSSIER_RACINE = Path.cwd()

# Valeurs par défaut si l'utilisateur appuie simplement sur Entrée
MENUS_DEFAUT = ["Dashboard","A propos"]
SOUS_MENUS_DEFAUT = ["Chapitre 1", "Chapitre 2"]


def nettoyer_nom(nom: str) -> str:
    """Transforme 'À propos !' en 'a_propos' (sans accents ni espaces) pour les fichiers et URLs."""
    nom_sans_accents = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode("ascii")
    nom_propre = nom_sans_accents.strip().lower().replace(" ", "_")
    return re.sub(r"[^a-z0-9_-]", "", nom_propre)


def demander_liste(invite_nb: str, invite_nom: str, defaut: list[str]) -> list[str]:
    """Demande un nombre d'éléments puis leur nom. Renvoie la liste par défaut si vide."""
    reponse = input(f"{invite_nb} (Entrée = défaut : {', '.join(defaut)}) : ").strip()
    if not reponse:
        return defaut
    try:
        nb = int(reponse)
    except ValueError:
        print("Nombre invalide, utilisation des valeurs par défaut.")
        return defaut

    if nb <= 0:
        return []

    elements = []
    for i in range(1, nb + 1):
        nom = input(f"  {invite_nom} {i}/{nb} : ").strip()
        elements.append(nom if nom else f"Item {i}")
    return elements


def creer_projet():
    titre_projet = input("Nom du nouveau projet (ex: Portail) : ").strip()
    if not titre_projet:
        print("Annulé : aucun nom saisi.")
        return

    nom_dossier = nettoyer_nom(titre_projet)
    projet_dir = DOSSIER_RACINE / nom_dossier

    if projet_dir.exists():
        print(f"Erreur : le dossier '{projet_dir}' existe déjà !")
        return

    # 1. Configuration interactive des menus et sous-menus
    print("\n--- Configuration de la navigation ---")
    menus = demander_liste("Nombre de menus principaux", "Nom du menu", MENUS_DEFAUT)
    if not menus:
        menus = MENUS_DEFAUT

    sous_menus = demander_liste(
        "Nombre de sous-menus (ex: chapitres, 0 pour aucun)",
        "Nom du sous-menu",
        SOUS_MENUS_DEFAUT
    )

    # 2. Création de l'arborescence des dossiers
    for d in ["core", "templates","sous_menus", "static", "data"]:
        (projet_dir / d).mkdir(parents=True, exist_ok=True)

    # 3. Génération dynamique du HTML de la barre latérale, des routes Python et des pages HTML
    liens_menu_html = ""
    routes_app_py = ""
    fichiers_html = {}
    fichiers_py = {}

    for i, label in enumerate(menus):
        slug = nettoyer_nom(label) or f"page_{i}"
        url = "/" if i == 0 else f"/{slug}"
        nom_fichier = "index.html" if i == 0 else f"{slug}.html"

        liens_menu_html += (
            f'        <a href="{url}" class="btn-nav '
            f'{{% if request.url.path == \'{url}\' %}}active{{% endif %}}">{label}</a>\n'
        )
        routes_app_py += (
            f'@app.get("{url}", response_class=HTMLResponse)\n'
            f'async def page_{slug}(request: Request):\n'
            f'    return templates.TemplateResponse(request, "{nom_fichier}", {{"titre": "{label}","chapitre" : CHAPITRE}})\n\n'
        )
        fichiers_html[f"templates/{nom_fichier}"] = (
            '{% extends "base.html" %}\n\n'
            "{% block content %}\n"
            f'    <div class="card">\n'
            f"        <h2>{label}</h2>\n"
            f"        <p>Contenu de la page <strong>{label}</strong> (<code>templates/{nom_fichier}</code>).</p>\n"
            f"    </div>\n"
            "{% endblock %}\n"
        )

    liens_sous_menu_html = ""
    if sous_menus:
        liens_sous_menu_html += '        <nav class="chapitres-list">\n'
        
        for j, sub_label in enumerate(sous_menus, start=1):
            sub_slug = nettoyer_nom(sub_label) or f"sous_menu_{j}"
            sub_fichier = f"{sub_slug}.py" 
            print (sub_label)           
            fichiers_py[f"sous_menus/{sub_fichier}"] =("""import os\n\n\n
def chapitre(chap):
    liste = {"message": "Bonjour "+ chap}
    return liste""")

        liens_sous_menu_html += (
            '        {% for chap in chapitre %}\n'
            '            <div class="chap-item">\n'
            '                <a href="/sousmenus/{{ chap }}" class="chap-link btn-nav2 '
            '{% if request.url.path == \'/sousmenus/\' + chap %}active{% endif %}">{{ chap| capitalize }}</a>\n'
            '            </div>\n'
            '        {% endfor %}\n'
            '        </nav>\n'
            )
        routes_app_py += (
                f'@app.get("/sousmenus/{{chap}}", response_class=HTMLResponse)\n'
                f'async def sub_sousmenus(request: Request, chap: str):\n'
                f'  mod = importlib.import_module(f"sous_menus.{{chap}}")\n'
                f'  message = mod.chapitre(chap)\n'
                f'  return templates.TemplateResponse(request, "sousmenus.html", {{"titre": chap , "chapitre": CHAPITRE, "message": message}})\n\n'
            )
        fichiers_html[f"templates/sousmenus.html"] = (
                """{% extends "base.html" %}\n
                {% block content %}\n
                   <div class="card">\n
                       <h2>{{titre}}</h2>\n
                       <p>Contenu du sous-menu <strong>{{titre}}</strong> (<code>templates/sousmenus.html</code>).</p>\n
                       <p>{{message.message}}</p>
                    </div>\n
                {% endblock %}\n"""
            )
    liens_sous_menu_html += "        </nav>\n"

    # 4. Assemblage de tous les fichiers du projet
    fichiers = {
        "requirements.txt": """fastapi
uvicorn
jinja2
python-multipart
""",
        ".gitignore": """.venv/
__pycache__/
*.pyc
.env
data/*.db
""",
        "core/__init__.py": "",
        "core/database.py": """import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / 'data' / 'app.db'

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contenu TEXT NOT NULL
            )
        ''')
""",
        "app.py": (
            "from contextlib import asynccontextmanager\n"
            "from pathlib import Path\n"
            "import os\n"
            "import importlib\n"
            "from fastapi import FastAPI, Request\n"
            "from fastapi.responses import HTMLResponse\n"
            "from fastapi.staticfiles import StaticFiles\n"
            "from fastapi.templating import Jinja2Templates\n"
            "from core.database import init_db\n\n\n"
            "@asynccontextmanager\n"
            "async def lifespan(app: FastAPI):\n"
            "    init_db()\n"
            "    yield\n\n\n"
            f'app = FastAPI(title="{titre_projet}", lifespan=lifespan)\n'
            'app.mount("/static", StaticFiles(directory="static"), name="static")\n'
            'templates = Jinja2Templates(directory="templates")\n\n\n'

"""def sous_menus():
        sousmenuspath = Path(__file__).parent / "sous_menus"
        sousmenus = [] 
        for file in sousmenuspath.iterdir():
            if file.is_file() :
                sousmenus.append(file.stem)
        return sousmenus\n\n\n"""

"""CHAPITRE = sous_menus()\n\n"""
            + routes_app_py
        ),
        "templates/base.html": f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{% block title %}}{titre_projet}{{% endblock %}}</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <aside class="sidebar">
        <h2>{titre_projet}</h2>
{liens_menu_html}{liens_sous_menu_html}    </aside>
    <main class="content">
        {{% block content %}}{{% endblock %}}
    </main>
</body>
</html>
""",
        "static/style.css": """* { box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }
body { margin: 0; display: flex; background: #f4f6f9; color: #1e293b; min-height: 100vh; }

.sidebar { width: 280px; background: #1e293b; color: white; padding: 20px; display: flex; flex-direction: column; gap: 10px; }
.sidebar h2 { margin-top: 0; font-size: 1.3rem; }
.btn-nav { display: block; padding: 10px 12px; background: #334155; color: white; text-decoration: none; border-radius: 6px; font-weight: 500; }
.btn-nav:hover { background: #475569; }
.chapitres-list { margin-top: 20px }
.chap-item { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
.chap-link { color: #e2e8f0; text-decoration: none; font-size: 0.92rem; flex: 1; padding: 6px; border-radius: 4px; }
.chap-link:hover { background: #334155; }
.btn-exo { text-decoration: none; padding: 4px 8px; background: #334155; border-radius: 4px; }

.content { flex: 1; padding: 30px 40px; max-width: 1100px; }
.card { background: white; padding: 24px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; }
.cards-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; }

.btn-primary { background: #2563eb; color: white; border: none; padding: 10px 16px; border-radius: 6px; cursor: pointer; text-decoration: none; font-weight: 500; }
.btn-danger { background: #e70c0c; color: white; border: none; margin-left: 16px; padding: 10px 16px; border-radius: 6px; cursor: pointer; text-decoration: none; font-weight: 500; }
.btn-secondary { background: #e2e8f0; color: #1e293b; padding: 10px 16px; border-radius: 6px; text-decoration: none; }

.btn-nav.active {
    background-color: #2563eb;
    color: #ffffff;
    font-weight: 700;
    box-shadow: 0 2px 6px rgba(37, 99, 235, 0.35);
}

.btn-nav2.active {
    background-color: #e9a513;
    color: #ffffff;
    font-weight: 700;
    box-shadow: 0 2px 6px rgba(233, 165, 19, 0.35);
}
.btn-desactive {
    pointer-events: none;
    opacity: 0.45;
    cursor: not-allowed;
    user-select: none;
}
""",
        "lancer_app.bat": f"""@echo off
title {titre_projet}
cd /d "%~dp0"

if not exist ".venv\\Scripts\\python.exe" (
    echo Creation de l'environnement virtuel...
    py -m venv .venv
    ".venv\\Scripts\\python.exe" -m pip install -r requirements.txt
)

start "" "http://127.0.0.1:8000"
".venv\\Scripts\\python.exe" -m uvicorn app:app --reload --port 8000
pause
""",
    }

    # Fusion avec toutes les pages HTML générées dynamiquement
    fichiers.update(fichiers_html)
    fichiers.update(fichiers_py)
    
    # 5. Écriture de tous les fichiers
    for chemin_relatif, contenu in fichiers.items():
        (projet_dir / chemin_relatif).write_text(contenu, encoding="utf-8")

    # 6. Optionnel : Initialisation d'un dépôt Git local (décommenter si besoin)
    # subprocess.run(["git", "init", "-b", "main"], cwd=projet_dir, check=True)
    # subprocess.run(["git", "add", "."], cwd=projet_dir, check=True)
    # subprocess.run(["git", "commit", "-m", "Initialisation du projet"], cwd=projet_dir, check=True)

    print(f"\nProjet créé avec succès dans : {projet_dir}")
    print(f"Pages générées : {', '.join(fichiers_html.keys())}")

    try:
        subprocess.Popen(["code", str(projet_dir)], shell=True)
        print("Ouverture de Visual Studio Code en cours...")
    except Exception as e:
        print(f"Impossible d'ouvrir VS Code automatiquement ({e}).")


if __name__ == "__main__":
    creer_projet()