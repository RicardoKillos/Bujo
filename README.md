# Bullet Journal (BuJo)

Bibliothèque Python orientée objet implémentant la méthodologie **Bullet Journal** (*rapid logging*, journaux quotidiens, mensuels et futurs, collections thématiques, indexation multi-critères et persistance JSON).

## Architecture du projet

* `main/entries.py` : Modèle des entrées (`Entry`, `Task`, `Event`, `Note`), statuts (`TaskStatus`) et signifiants (`Signifier`).

* `main/daily_log.py` : Gestion d'un journal quotidien (`DailyLog`) et rendu *rapid logging*.

* `main/monthly_log.py` : Gestion d'un journal mensuel (`MonthlyLog`) et de ses objectifs.

* `main/future_log.py` : Planification des entrées sur les mois à venir (`FutureLog`).

* `main/collections.py` : Regroupement thématique des entrées (`Collection`, `CollectionManager`).
* `main/index.py` : Recherche rapide par date, type, signifiant ou mot-clé (`Index`).

* `main/journal.py` : Point d'entrée central (`Journal`) orchestrant les logs, migrations et collections.

* `main/json_exporter.py` : Sauvegarde et chargement d'un journal au format JSON (`JSONExporter`).

* `main/exceptions.py` : Hiérarchie d'exceptions métier (`BujoError`).

* `main/logger.py` : Journalisation dans `logs/debug.log` et `logs/error.log`.


## Installation

```bash
python -m venv .venv
# Windows PowerShell :
.\.venv\Scripts\Activate.ps1
# macOS / Linux :
source .venv/bin/activate

pip install -r requirements.txt
