# Bullet Journal (BuJo)

[![CI Bullet Journal](https://github.com/RicardoKillos/Bujo/actions/workflows/ci.yml/badge.svg)](https://github.com/RicardoKillos/Bujo/actions/workflows/ci.yml)

Bibliothèque Python orientée objet implémentant la méthodologie **Bullet Journal** (*rapid logging*, journaux quotidiens, mensuels et futurs, collections thématiques, indexation multi-critères, export Markdown et persistance JSON).

## Sommaire

* [Fonctionnalités](#fonctionnalités)
* [Symboles du rapid logging](#symboles-du-rapid-logging)
* [Structure du dépôt](#structure-du-dépôt)
* [Prérequis et installation](#prérequis-et-installation)
* [Utilisation](#utilisation)
* [Journalisation (logs)](#journalisation-logs)
* [Tests, qualité du code et documentation](#tests-qualité-du-code-et-documentation)
* [Intégration continue (CI)](#intégration-continue-ci)
* [Limites connues](#limites-connues)
* [Auteurs](#auteurs)

## Fonctionnalités

* **Niveau 1 — Socle** : création de tâches (`Task`), d'événements (`Event` avec date et heure optionnelle) et de notes (`Note`) héritant d'une classe abstraite `Entry` ; identifiant unique UUID4 ; cycle de vie complet d'une tâche (`TODO`, `DONE`, `MIGRATED`, `SCHEDULED`, `CANCELLED`) protégé par exceptions métier.
* **Niveau 2 — Méthode Bullet Journal** : organisation en `DailyLog` et `MonthlyLog` (avec objectifs mensuels), migration d'une tâche entre jours ou mois (avec rollback en cas d'erreur d'index ou de `FutureLog`), signifiants (`*` priorité, `!` idée) et rendu texte *rapid logging*.
* **Niveau 3 — Fonctionnalités avancées** : `FutureLog` pour la planification à venir, collections thématiques (`Collection`, `CollectionManager`), recherche rapide via `Index` (par date, plage de dates, type, signifiant ou mot-clé), export Markdown (`DailyLog` et `MonthlyLog`) et sauvegarde/rechargement JSON (`JSONExporter`).

## Symboles du rapid logging

| Symbole | Type / Signification | Représentation en code |
| :---: | :--- | :--- |
| `•` | Tâche à faire | `TaskStatus.TODO` |
| `×` | Tâche terminée | `TaskStatus.DONE` |
| `>` | Tâche migrée | `TaskStatus.MIGRATED` |
| `<` | Tâche planifiée | `TaskStatus.SCHEDULED` |
| `~` | Tâche abandonnée | `TaskStatus.CANCELLED` |
| `○` | Événement | `Event` |
| `–` | Note | `Note` |
| `*` | Signifiant : priorité | `Signifier.PRIORITY` |
| `!` | Signifiant : idée | `Signifier.IDEA` |

## Structure du dépôt

```text
Bujo/
├── .github/
│   └── workflows/
│       └── ci.yml              # Pipeline GitHub Actions (qualité, tests, doc)
├── docs/
│   ├── conf.py                 # Configuration Sphinx
│   └── index.rst               # Sommaire autodoc de la documentation
├── logs/
│   ├── debug.log               # Journaux de niveau DEBUG et supérieur
│   └── error.log               # Journaux de niveau ERROR et CRITICAL
├── main/
│   ├── __init__.py
│   ├── collections.py          # Collection et CollectionManager
│   ├── daily_log.py            # DailyLog et export Markdown
│   ├── entries.py              # Entry, Task, Event, Note, TaskStatus, Signifier
│   ├── exceptions.py           # Hiérarchie d'exceptions BujoError
│   ├── exeptions.py            # Alias de compatibilité vers exceptions.py
│   ├── future_log.py           # FutureLog (planification par mois)
│   ├── index.py                # Index et recherches multi-critères
│   ├── journal.py              # Point d'entrée central (Journal)
│   ├── json_exporter.py        # Sauvegarde / chargement JSON (JSONExporter)
│   ├── logger.py               # Configuration du module logging
│   └── monthly_log.py          # MonthlyLog, objectifs et export Markdown
├── tests/
│   ├── test_collections.py
│   ├── test_daily_log.py
│   ├── test_entries.py
│   ├── test_futur_log.py
│   ├── test_index.py
│   ├── test_journal.py
│   ├── test_json_exporter.py
│   ├── test_logger.py
│   └── test_monthly_log.py
├── .gitignore
├── README.md
├── demo.py                     # Script de démonstration
└── requirements.txt            # Dépendances de test, lint et documentation
```

## Prérequis et installation

Le package `main/` repose uniquement sur la bibliothèque standard de **Python 3.12** ; `requirements.txt` regroupe les outils de développement (`pytest`, `pytest-cov`, `flake8`, `pydocstyle`, `sphinx`).

```bash
git clone [https://github.com/RicardoKillos/Bujo.git](https://github.com/RicardoKillos/Bujo.git)
cd Bujo
```

### Option 1 : `venv` (standard Python)

```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### Option 2 : Anaconda / Conda

```bash
conda create -n bujo python=3.12 -y
conda activate bujo
pip install -r requirements.txt
```

## Utilisation

### Lancer la démonstration

```bash
python demo.py
```

### Exemple rapide en Python

Le point d'entrée principal de la bibliothèque est la classe `Journal` (`main/journal.py`) :

```python
from datetime import date, time

from main.entries import Event, Note, Signifier, Task
from main.journal import Journal
from main.json_exporter import JSONExporter

journal = Journal()
jour = date(2026, 12, 16)
lendemain = date(2026, 12, 17)

# Création et ajout des trois types d'entrées
tache = Task("Réviser Python", "Chapitre 3", jour, Signifier.PRIORITY)
evenement = Event(
    "Soutenance",
    "Présentation BuJo",
    jour,
    date(2026, 12, 18),
    time(14, 0),
)
note = Note("Idée", "Ajouter un mode CLI", jour, Signifier.IDEA)

journal.add_entry(tache)
journal.add_entry(evenement)
journal.add_entry(note)

# Cycle de vie, planification et collections
journal.migrate_task(tache.id, lendemain)
journal.complete_task(tache.id)

tache_future = Task("Préparer le bilan", "T1 2027", date(2027, 1, 10))
journal.add_entry(tache_future)
journal.schedule_task(tache_future.id)

col_id = journal.create_collection("Projet Python", "Tâches de dev")
journal.add_entry_to_collection(tache.id, col_id)

# Recherche via l'Index
par_periode = journal.index.search_by_date_range(jour, lendemain)
prioritaires = journal.index.search_by_signifier(Signifier.PRIORITY)
par_mot_cle = journal.index.search_by_keyword("CLI")

print("Entrées (16-17 déc.) :", len(par_periode))
print("Prioritaires :", [e.name for e in prioritaires])
print("Mot-clé 'CLI' :", [e.name for e in par_mot_cle])

# Affichage et exports (Markdown et JSON)
print(journal.get_daily_log(jour).render())
journal.get_daily_log(lendemain).export_markdown("daily.md")
journal.get_monthly_log(2026, 12).export_markdown("monthly.md")
JSONExporter(journal).save_to_json("sauvegarde.json")
```

## Journalisation (logs)

Le module `main/logger.py` crée automatiquement le dossier `logs/` à la racine du projet et alimente deux fichiers en UTF-8 :

* `logs/debug.log` : enregistre l'ensemble des événements à partir du niveau `DEBUG` (ajouts, suppressions, migrations, complétions, planifications, annulations et erreurs).
* `logs/error.log` : enregistre uniquement les niveaux `ERROR` et `CRITICAL` (notamment via les exceptions `BujoError`).

## Tests, qualité du code et documentation

```bash
# Tests unitaires et rapport de couverture (339 tests, ~96 % lors de la dernière exécution)
python -m pytest -v --cov=main --cov-report=term-missing

# Vérification PEP 8 (flake8) et docstrings PEP 257 (pydocstyle)
flake8 main demo.py
pydocstyle main demo.py

# Génération de la documentation HTML Sphinx
sphinx-build -b html docs docs/_build/html
```

Pour consulter la documentation HTML générée dans un navigateur :

* **Windows (PowerShell)** : `start docs\_build\html\index.html`
* **macOS** : `open docs/_build/html/index.html`
* **Linux** : `xdg-open docs/_build/html/index.html`

## Intégration continue (CI)

Le workflow `.github/workflows/ci.yml` s'exécute automatiquement sur Ubuntu (Python 3.12) à chaque `push` sur `main` ou `feat/*` et à chaque `pull_request` vers `main`. Il enchaîne quatre contrôles :

1. Respect de PEP 8 sur `main` et `demo.py` (`flake8`).
2. Présence et conformité des docstrings sur `main` et `demo.py` (`pydocstyle`).
3. Exécution complète des tests avec seuil de couverture bloquant à **90 %** (`python -m pytest -v --cov=main --cov-fail-under=90`).
4. Compilation de la documentation HTML (`sphinx-build`).

## Limites connues

* **Périmètre de `JSONExporter`** : l'export et le rechargement ne couvrent que la liste des `entries` (les objets rechargés reçoivent de nouveaux `id` et `creation_date`). Les collections, les objectifs mensuels et l'inscription des tâches `SCHEDULED` dans le `FutureLog` ne sont pas encore persistés.
* **Bruit dans `logs/error.log`** : `BujoError.__init__` journalise au niveau `ERROR` à chaque instanciation, ce qui inclut les exceptions `EntryNotFoundError` levées en interne lors de vérifications d'existence (par exemple dans `add_entry` ou `get_daily_log`).
* **Périmètre du lint en CI** : `flake8` et `pydocstyle` sont exécutés sur `main` et `demo.py` ; le dossier `tests/` n'est pas encore inclus dans cette vérification.
* **Évolutions envisagées** : persistance complète (JSON enrichi ou base SQLite), interface CLI (`argparse`), interface graphique et recherche combinée multi-critères.

## Auteurs

Projet réalisé dans le cadre du cursus d'ingénieur à **CY Tech** :

* Alexandre
* Ismail
