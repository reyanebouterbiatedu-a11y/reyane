#!/usr/bin/env python3
"""
Fichier WSGI pour le déploiement en production
"""

import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Importer l'application Flask
from app import app

if __name__ == "__main__":
    # Configuration pour la production
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=False
    )
