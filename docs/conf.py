"""Configuration Sphinx pour la documentation du projet Bullet Journal."""

import os
import sys

sys.path.insert(0, os.path.abspath(".."))

project = "Bullet Journal (BuJo)"
copyright = "2026, Équipe BuJo"
author = "Équipe BuJo"
release = "1.0.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "alabaster"
