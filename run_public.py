#!/usr/bin/env python3
"""
Script pour lancer CultureRadar avec accès public via ngrok
"""

import os
import sys
from pyngrok import ngrok
import threading
import time

def start_flask_app():
    """Lance l'application Flask en arrière-plan"""
    os.system("python app.py")

def main():
    print("🚀 Lancement de CultureRadar avec accès public...")
    print("=" * 50)
    
    # Démarrer Flask en arrière-plan
    flask_thread = threading.Thread(target=start_flask_app)
    flask_thread.daemon = True
    flask_thread.start()
    
    # Attendre que Flask démarre
    print("⏳ Démarrage de Flask...")
    time.sleep(3)
    
    try:
        # Créer le tunnel ngrok
        print("🌐 Création du tunnel public...")
        public_url = ngrok.connect(5000)
        
        print("\n" + "=" * 50)
        print("🎉 CultureRadar est maintenant accessible publiquement !")
        print("=" * 50)
        print(f"🌍 URL Publique: {public_url}")
        print(f"🏠 URL Locale: http://localhost:5000")
        print("=" * 50)
        print("💡 Partagez l'URL publique avec qui vous voulez !")
        print("⚠️  Appuyez sur Ctrl+C pour arrêter le serveur")
        print("=" * 50)
        
        # Garder le script en vie
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        ngrok.kill()
        print("✅ Serveur arrêté. Merci d'avoir utilisé CultureRadar !")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        ngrok.kill()

if __name__ == "__main__":
    main()
