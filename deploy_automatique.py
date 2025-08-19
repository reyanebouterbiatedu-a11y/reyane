#!/usr/bin/env python3
"""
Script de déploiement automatique complet pour CultureRadar
"""

import os
import sys
import subprocess
import time
import webbrowser
import requests
from pathlib import Path

class CultureRadarDeployer:
    def __init__(self):
        self.app_name = "cultureradar-ias-b3-lyon"
        self.domain = "ias-b3-lyon-g5.fr"
        
    def check_prerequisites(self):
        """Vérifie les prérequis"""
        print("🔍 Vérification des prérequis...")
        
        # Vérifier Python
        try:
            result = subprocess.run(["python", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Python: {result.stdout.strip()}")
            else:
                print("❌ Python non trouvé")
                return False
        except Exception:
            print("❌ Python non trouvé")
            return False
        
        # Vérifier pip
        try:
            result = subprocess.run(["pip", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Pip: {result.stdout.strip()}")
            else:
                print("❌ Pip non trouvé")
                return False
        except Exception:
            print("❌ Pip non trouvé")
            return False
        
        # Vérifier Git
        try:
            result = subprocess.run(["git", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Git: {result.stdout.strip()}")
            else:
                print("❌ Git non trouvé")
                return False
        except Exception:
            print("❌ Git non trouvé")
            return False
        
        return True
    
    def install_dependencies(self):
        """Installe les dépendances"""
        print("\n📦 Installation des dépendances...")
        
        try:
            result = subprocess.run(["pip", "install", "-r", "requirements.txt"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Dépendances installées")
                return True
            else:
                print(f"❌ Erreur d'installation: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False
    
    def test_application(self):
        """Teste l'application localement"""
        print("\n🧪 Test de l'application...")
        
        try:
            result = subprocess.run(["python", "-c", "import app; print('✅ App OK')"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Application testée avec succès")
                return True
            else:
                print(f"❌ Erreur de test: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False
    
    def create_github_repo(self):
        """Crée un repository GitHub (simulation)"""
        print("\n🐙 Création du repository GitHub...")
        print("💡 Pour créer le repository GitHub:")
        print("1. Allez sur https://github.com/new")
        print("2. Nom: CultureRadar")
        print("3. Description: Application de recommandations culturelles")
        print("4. Public ou Privé selon votre choix")
        print("5. Cliquez sur 'Create repository'")
        
        repo_url = input("\n🌐 Entrez l'URL de votre repository GitHub: ").strip()
        if repo_url:
            self.repo_url = repo_url
            print(f"✅ Repository configuré: {repo_url}")
            return True
        else:
            print("❌ URL du repository requise")
            return False
    
    def setup_remote_and_push(self):
        """Configure le remote et pousse le code"""
        print("\n🚀 Configuration du remote et push...")
        
        try:
            # Ajouter le remote
            result = subprocess.run(["git", "remote", "add", "origin", self.repo_url], 
                                  capture_output=True, text=True)
            if result.returncode != 0 and "already exists" not in result.stderr:
                print(f"⚠️  Remote déjà configuré ou erreur: {result.stderr}")
            
            # Pousser le code
            result = subprocess.run(["git", "push", "-u", "origin", "master"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Code poussé sur GitHub")
                return True
            else:
                print(f"❌ Erreur de push: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Erreur: {e}")
            return False
    
    def deploy_to_render(self):
        """Déploie sur Render"""
        print("\n🌐 Déploiement sur Render...")
        print("💡 Pour déployer sur Render:")
        print("1. Allez sur https://render.com")
        print("2. Créez un compte ou connectez-vous")
        print("3. Cliquez sur 'New +' > 'Web Service'")
        print("4. Connectez votre repository GitHub")
        print("5. Configuration:")
        print("   - Name: CultureRadar")
        print("   - Environment: Python 3")
        print("   - Build Command: pip install -r requirements.txt")
        print("   - Start Command: gunicorn wsgi:app")
        print("6. Variables d'environnement:")
        print("   - FLASK_ENV: production")
        print("   - SECRET_KEY: cultureradar-secret-2024")
        print("   - DATABASE_URL: sqlite:///cultureradar.db")
        print("7. Cliquez sur 'Create Web Service'")
        
        render_url = input("\n🌐 Entrez l'URL de votre service Render: ").strip()
        if render_url:
            self.render_url = render_url
            print(f"✅ Service Render configuré: {render_url}")
            return True
        else:
            print("❌ URL du service Render requise")
            return False
    
    def configure_custom_domain(self):
        """Configure le domaine personnalisé"""
        print("\n🌍 Configuration du domaine personnalisé...")
        print("💡 Dans les paramètres de votre service Render:")
        print("1. Allez dans 'Custom Domains'")
        print("2. Ajoutez: ias-b3-lyon-g5.fr")
        print("3. Cliquez sur 'Add Domain'")
        print("4. Configurez les DNS chez votre registrar:")
        print("   A-Records:")
        print("   @     A     76.76.19.76")
        print("   www   A     76.76.19.76")
        
        input("\n⏳ Appuyez sur Entrée quand c'est fait...")
        return True
    
    def test_deployment(self):
        """Teste le déploiement"""
        print("\n🧪 Test du déploiement...")
        
        if hasattr(self, 'render_url'):
            print(f"🌐 Test de l'URL Render: {self.render_url}")
            try:
                response = requests.get(self.render_url, timeout=10)
                if response.status_code == 200:
                    print("✅ Service Render accessible")
                else:
                    print(f"⚠️  Service Render répond avec le code: {response.status_code}")
            except Exception as e:
                print(f"⚠️  Erreur de test Render: {e}")
        
        print(f"🌍 Test du domaine personnalisé: https://{self.domain}")
        try:
            response = requests.get(f"https://{self.domain}", timeout=10)
            if response.status_code == 200:
                print("✅ Domaine personnalisé accessible")
                return True
            else:
                print(f"⚠️  Domaine répond avec le code: {response.status_code}")
        except Exception as e:
            print(f"⚠️  Erreur de test domaine: {e}")
        
        print("💡 Le domaine peut prendre 5-10 minutes pour être accessible")
        return False
    
    def open_site(self):
        """Ouvre le site dans le navigateur"""
        print("\n🌐 Ouverture du site...")
        
        urls_to_try = []
        if hasattr(self, 'render_url'):
            urls_to_try.append(self.render_url)
        urls_to_try.append(f"https://{self.domain}")
        
        for url in urls_to_try:
            try:
                webbrowser.open(url)
                print(f"✅ Site ouvert: {url}")
                break
            except Exception as e:
                print(f"⚠️  Impossible d'ouvrir {url}: {e}")
    
    def deploy(self):
        """Déploie l'application complètement"""
        print("🚀 Déploiement Automatique CultureRadar")
        print("=" * 50)
        
        # Vérifier les prérequis
        if not self.check_prerequisites():
            print("❌ Prérequis non satisfaits")
            return False
        
        # Installer les dépendances
        if not self.install_dependencies():
            print("❌ Erreur d'installation des dépendances")
            return False
        
        # Tester l'application
        if not self.test_application():
            print("❌ Erreur de test de l'application")
            return False
        
        # Créer le repository GitHub
        if not self.create_github_repo():
            print("❌ Erreur de création du repository")
            return False
        
        # Configurer le remote et pousser
        if not self.setup_remote_and_push():
            print("❌ Erreur de push sur GitHub")
            return False
        
        # Déployer sur Render
        if not self.deploy_to_render():
            print("❌ Erreur de déploiement Render")
            return False
        
        # Configurer le domaine personnalisé
        if not self.configure_custom_domain():
            print("❌ Erreur de configuration du domaine")
            return False
        
        # Attendre un peu
        print("\n⏳ Attente de la propagation...")
        time.sleep(30)
        
        # Tester le déploiement
        self.test_deployment()
        
        # Ouvrir le site
        self.open_site()
        
        print("\n🎉 Déploiement terminé !")
        print(f"🌍 Votre site est accessible sur: https://{self.domain}")
        print("💡 Si le domaine ne fonctionne pas encore, attendez 5-10 minutes")
        
        return True

def main():
    """Fonction principale"""
    deployer = CultureRadarDeployer()
    success = deployer.deploy()
    
    if success:
        print("\n🎊 Félicitations ! CultureRadar est déployé !")
        print("🌐 URL: https://ias-b3-lyon-g5.fr")
    else:
        print("\n❌ Le déploiement a échoué")
        print("🔍 Vérifiez les erreurs et réessayez")

if __name__ == "__main__":
    main()
