#!/usr/bin/env python3
"""
Script de test local pour CultureRadar
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def test_requirements():
    """Teste que toutes les dépendances sont installées"""
    print("🔍 Vérification des dépendances...")
    
    required_packages = [
        'flask', 'flask_sqlalchemy', 'flask_login', 'gunicorn',
        'pandas', 'dash', 'plotly', 'requests'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            missing.append(package)
            print(f"❌ {package}")
    
    if missing:
        print(f"\n⚠️  Packages manquants: {', '.join(missing)}")
        print("💡 Installez-les avec: pip install -r requirements.txt")
        return False
    
    print("✅ Toutes les dépendances sont installées")
    return True

def test_app_import():
    """Teste que l'application peut être importée"""
    print("\n🔍 Test d'import de l'application...")
    
    try:
        import app
        print("✅ Application importée avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur d'import: {e}")
        return False

def test_database():
    """Teste la base de données"""
    print("\n🔍 Test de la base de données...")
    
    try:
        from app import db
        with app.app_context():
            db.create_all()
            print("✅ Base de données initialisée")
        return True
    except Exception as e:
        print(f"❌ Erreur de base de données: {e}")
        return False

def test_static_files():
    """Teste que les fichiers statiques existent"""
    print("\n🔍 Vérification des fichiers statiques...")
    
    static_dir = Path("static")
    required_files = [
        "style.css",
        "components.css", 
        "logo.svg",
        "logo-large.svg",
        "favicon.svg"
    ]
    
    missing = []
    for file in required_files:
        if (static_dir / file).exists():
            print(f"✅ {file}")
        else:
            missing.append(file)
            print(f"❌ {file}")
    
    if missing:
        print(f"\n⚠️  Fichiers manquants: {', '.join(missing)}")
        return False
    
    print("✅ Tous les fichiers statiques sont présents")
    return True

def test_templates():
    """Teste que les templates existent"""
    print("\n🔍 Vérification des templates...")
    
    templates_dir = Path("templates")
    required_templates = [
        "base.html",
        "index.html",
        "events.html",
        "login.html",
        "register.html"
    ]
    
    missing = []
    for template in required_templates:
        if (templates_dir / template).exists():
            print(f"✅ {template}")
        else:
            missing.append(template)
            print(f"❌ {template}")
    
    if missing:
        print(f"\n⚠️  Templates manquants: {', '.join(missing)}")
        return False
    
    print("✅ Tous les templates sont présents")
    return True

def start_local_server():
    """Démarre le serveur local pour test"""
    print("\n🚀 Démarrage du serveur local...")
    
    try:
        # Démarrer Flask en arrière-plan
        process = subprocess.Popen(
            ["python", "app.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Attendre que le serveur démarre
        time.sleep(3)
        
        # Vérifier que le processus fonctionne
        if process.poll() is None:
            print("✅ Serveur local démarré sur http://localhost:5000")
            
            # Ouvrir dans le navigateur
            try:
                webbrowser.open("http://localhost:5000")
                print("🌐 Navigateur ouvert automatiquement")
            except:
                print("💡 Ouvrez manuellement: http://localhost:5000")
            
            print("\n🔄 Serveur en cours d'exécution...")
            print("⚠️  Appuyez sur Ctrl+C pour arrêter")
            
            try:
                process.wait()
            except KeyboardInterrupt:
                print("\n🛑 Arrêt du serveur...")
                process.terminate()
                print("✅ Serveur arrêté")
            
            return True
        else:
            print("❌ Le serveur s'est arrêté")
            return False
            
    except Exception as e:
        print(f"❌ Erreur de démarrage: {e}")
        return False

def main():
    """Fonction principale"""
    print("🧪 Test Local CultureRadar")
    print("=" * 40)
    
    # Tests préliminaires
    tests = [
        test_requirements,
        test_app_import,
        test_database,
        test_static_files,
        test_templates
    ]
    
    all_passed = True
    for test in tests:
        if not test():
            all_passed = False
    
    if not all_passed:
        print("\n❌ Certains tests ont échoué")
        print("🔧 Corrigez les problèmes avant le déploiement")
        return
    
    print("\n🎉 Tous les tests sont passés !")
    print("✅ L'application est prête pour le déploiement")
    
    # Demander si l'utilisateur veut tester localement
    response = input("\n🚀 Voulez-vous tester le serveur local ? (o/n): ")
    if response.lower() in ['o', 'oui', 'y', 'yes']:
        start_local_server()
    else:
        print("💡 Vous pouvez maintenant déployer sur Render !")
        print("📖 Suivez le guide: DEPLOIEMENT_RAPIDE.md")

if __name__ == "__main__":
    main()
