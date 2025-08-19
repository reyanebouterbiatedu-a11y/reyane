#!/usr/bin/env python3
"""
Script de déploiement automatique sur Render
"""

import os
import requests
import json
import time
from datetime import datetime

class RenderDeployer:
    def __init__(self):
        self.api_key = os.environ.get('RENDER_API_KEY')
        self.service_id = os.environ.get('RENDER_SERVICE_ID')
        self.base_url = "https://api.render.com/v1"
        
    def deploy(self):
        """Déploie l'application sur Render"""
        if not self.api_key or not self.service_id:
            print("❌ Variables d'environnement manquantes")
            print("   RENDER_API_KEY et RENDER_SERVICE_ID requis")
            return False
            
        print("🚀 Déploiement sur Render...")
        
        # Déclencher le déploiement
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        deploy_url = f"{self.base_url}/services/{self.service_id}/deploys"
        
        try:
            response = requests.post(deploy_url, headers=headers)
            if response.status_code == 201:
                deploy_data = response.json()
                deploy_id = deploy_data['id']
                print(f"✅ Déploiement déclenché: {deploy_id}")
                
                # Attendre la fin du déploiement
                return self.wait_for_deploy(deploy_id)
            else:
                print(f"❌ Erreur: {response.status_code}")
                print(response.text)
                return False
                
        except Exception as e:
            print(f"❌ Erreur de déploiement: {e}")
            return False
    
    def wait_for_deploy(self, deploy_id):
        """Attend la fin du déploiement"""
        print("⏳ Attente de la fin du déploiement...")
        
        headers = {
            'Authorization': f'Bearer {self.api_key}'
        }
        
        max_wait = 300  # 5 minutes max
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                response = requests.get(
                    f"{self.base_url}/services/{self.service_id}/deploys/{deploy_id}",
                    headers=headers
                )
                
                if response.status_code == 200:
                    deploy_data = response.json()
                    status = deploy_data['status']
                    
                    print(f"📊 Statut: {status}")
                    
                    if status == 'live':
                        print("🎉 Déploiement réussi !")
                        return True
                    elif status in ['failed', 'canceled']:
                        print(f"❌ Déploiement échoué: {status}")
                        return False
                    
                    time.sleep(10)  # Attendre 10 secondes
                else:
                    print(f"❌ Erreur lors de la vérification: {response.status_code}")
                    return False
                    
            except Exception as e:
                print(f"❌ Erreur: {e}")
                return False
        
        print("⏰ Timeout du déploiement")
        return False
    
    def get_service_info(self):
        """Récupère les informations du service"""
        if not self.api_key or not self.service_id:
            return None
            
        headers = {
            'Authorization': f'Bearer {self.api_key}'
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/services/{self.service_id}",
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception:
            return None

def main():
    """Fonction principale"""
    print("🌐 Déploiement CultureRadar sur Render")
    print("=" * 50)
    
    deployer = RenderDeployer()
    
    # Vérifier les informations du service
    service_info = deployer.get_service_info()
    if service_info:
        print(f"📋 Service: {service_info.get('name', 'N/A')}")
        print(f"🌍 URL: {service_info.get('serviceUrl', 'N/A')}")
        print(f"📊 Statut: {service_info.get('status', 'N/A')}")
        print()
    
    # Déployer
    success = deployer.deploy()
    
    if success:
        print("\n🎉 Déploiement terminé avec succès !")
        print("🌍 Votre site est maintenant accessible sur Render")
        print("💡 Configurez votre domaine personnalisé dans les paramètres Render")
    else:
        print("\n❌ Déploiement échoué")
        print("🔍 Vérifiez les logs et réessayez")

if __name__ == "__main__":
    main()
