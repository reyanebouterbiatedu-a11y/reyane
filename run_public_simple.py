#!/usr/bin/env python3
"""
Script simple pour lancer CultureRadar avec accès public via localtunnel
"""

import os
import subprocess
import time
import webbrowser

def main():
    print("🚀 Lancement de CultureRadar avec accès public...")
    print("=" * 60)
    
    # Démarrer Flask en arrière-plan
    print("⏳ Démarrage de Flask...")
    flask_process = subprocess.Popen(["python", "app.py"], 
                                   stdout=subprocess.PIPE, 
                                   stderr=subprocess.PIPE)
    
    # Attendre que Flask démarre
    time.sleep(5)
    
    print("🌐 Création du tunnel public avec localtunnel...")
    print("💡 Note: Une fenêtre de navigateur va s'ouvrir pour confirmer le tunnel")
    
    try:
        # Créer le tunnel localtunnel
        tunnel_process = subprocess.Popen(["lt", "--port", "5000", "--subdomain", "cultureradar"],
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE)
        
        # Attendre un peu pour que le tunnel se crée
        time.sleep(3)
        
        print("\n" + "=" * 60)
        print("🎉 CultureRadar est maintenant accessible publiquement !")
        print("=" * 60)
        print("🌍 URL Publique: https://cultureradar.loca.lt")
        print("🏠 URL Locale: http://localhost:5000")
        print("=" * 60)
        print("💡 Partagez l'URL publique avec qui vous voulez !")
        print("⚠️  Appuyez sur Ctrl+C pour arrêter le serveur")
        print("=" * 60)
        
        # Ouvrir le site dans le navigateur
        webbrowser.open("https://cultureradar.loca.lt")
        
        # Garder le script en vie
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Arrêt du serveur...")
        flask_process.terminate()
        tunnel_process.terminate()
        print("✅ Serveur arrêté. Merci d'avoir utilisé CultureRadar !")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        flask_process.terminate()
        tunnel_process.terminate()

if __name__ == "__main__":
    main()
