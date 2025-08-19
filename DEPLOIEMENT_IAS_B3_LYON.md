# 🌐 Déploiement CultureRadar sur ias-b3-lyon-g5.fr

Ce guide vous explique comment déployer CultureRadar sur votre domaine personnalisé `https://ias-b3-lyon-g5.fr`.

## 🎯 **Objectif Final**
- ✅ Site accessible sur `https://ias-b3-lyon-g5.fr`
- ✅ Certificat SSL automatique
- ✅ Déploiement automatique depuis GitHub
- ✅ Performance optimisée

---

## 🚀 **Option 1: Déploiement sur Votre Serveur**

### **Prérequis**
- Serveur Linux (Ubuntu 20.04+ recommandé)
- Domaine `ias-b3-lyon-g5.fr` pointant vers votre serveur
- Accès SSH root

### **Étapes de Déploiement**

#### **1. Préparation du Serveur**
```bash
# Mise à jour du système
sudo apt update && sudo apt upgrade -y

# Installation des dépendances
sudo apt install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx

# Création de l'utilisateur web
sudo useradd -r -s /bin/false www-data
```

#### **2. Déploiement de l'Application**
```bash
# Création du répertoire
sudo mkdir -p /var/www/cultureradar
sudo chown www-data:www-data /var/www/cultureradar

# Copie des fichiers (depuis votre machine locale)
scp -r ./* user@your-server:/var/www/cultureradar/

# Configuration des permissions
sudo chown -R www-data:www-data /var/www/cultureradar
sudo chmod -R 755 /var/www/cultureradar
```

#### **3. Configuration Python**
```bash
cd /var/www/cultureradar

# Création de l'environnement virtuel
sudo -u www-data python3 -m venv venv
sudo -u www-data venv/bin/pip install -r requirements.txt
```

#### **4. Configuration Nginx**
```bash
# Copie de la configuration
sudo cp nginx_config.conf /etc/nginx/sites-available/cultureradar

# Activation du site
sudo ln -s /etc/nginx/sites-available/cultureradar /etc/nginx/sites-enabled/

# Test de la configuration
sudo nginx -t

# Redémarrage de Nginx
sudo systemctl restart nginx
```

#### **5. Configuration SSL avec Let's Encrypt**
```bash
# Obtention du certificat SSL
sudo certbot --nginx -d ias-b3-lyon-g5.fr -d www.ias-b3-lyon-g5.fr

# Renouvellement automatique
sudo crontab -e
# Ajouter : 0 12 * * * /usr/bin/certbot renew --quiet
```

#### **6. Service Systemd**
```bash
# Copie du service
sudo cp cultureradar.service /etc/systemd/system/

# Activation et démarrage
sudo systemctl daemon-reload
sudo systemctl enable cultureradar
sudo systemctl start cultureradar

# Vérification du statut
sudo systemctl status cultureradar
```

---

## 🌍 **Option 2: Services d'Hébergement**

### **A. Render (Gratuit)**

1. **Créer un compte** sur [render.com](https://render.com)
2. **Connecter votre repository GitHub**
3. **Créer un nouveau Web Service**
4. **Configuration :**
   - **Build Command :** `pip install -r requirements.txt`
   - **Start Command :** `gunicorn wsgi:app`
   - **Environment Variables :**
     - `FLASK_ENV=production`
     - `SECRET_KEY=votre_cle_secrete`

5. **Configuration du domaine personnalisé :**
   - Dans les paramètres du service
   - Ajouter `ias-b3-lyon-g5.fr`
   - Configurer les DNS selon les instructions

### **B. Railway (Alternative)**

1. **Créer un compte** sur [railway.app](https://railway.app)
2. **Importer depuis GitHub**
3. **Configuration automatique** avec `railway.json`
4. **Variables d'environnement :**
   - `FLASK_ENV=production`
   - `SECRET_KEY=votre_cle_secrete`

---

## 🔧 **Configuration DNS**

### **Chez votre registrar (OVH, GoDaddy, etc.)**

#### **A-Records :**
```
@     A     VOTRE_IP_SERVEUR
www   A     VOTRE_IP_SERVEUR
```

#### **CNAME (si nécessaire) :**
```
*     CNAME     ias-b3-lyon-g5.fr
```

### **Vérification DNS :**
```bash
# Vérifier la propagation
nslookup ias-b3-lyon-g5.fr
dig ias-b3-lyon-g5.fr

# Tester la connectivité
ping ias-b3-lyon-g5.fr
```

---

## 📱 **Test et Validation**

### **Vérifications Post-Déploiement**

1. **Accessibilité :**
   - ✅ `https://ias-b3-lyon-g5.fr` se charge
   - ✅ Certificat SSL valide
   - ✅ Redirection HTTPS automatique

2. **Fonctionnalités :**
   - ✅ Logo et design s'affichent
   - ✅ Navigation fonctionne
   - ✅ Formulaires marchent
   - ✅ Base de données accessible

3. **Performance :**
   - ✅ Temps de chargement < 3s
   - ✅ Images optimisées
   - ✅ CSS/JS minifiés

---

## 🆘 **Dépannage**

### **Problèmes Courants**

#### **Site ne se charge pas :**
```bash
# Vérifier le service
sudo systemctl status cultureradar

# Vérifier Nginx
sudo systemctl status nginx

# Vérifier les logs
sudo tail -f /var/log/nginx/cultureradar_error.log
sudo journalctl -u cultureradar -f
```

#### **Erreur SSL :**
```bash
# Renouveler le certificat
sudo certbot renew --force-renewal

# Vérifier la configuration Nginx
sudo nginx -t
sudo systemctl reload nginx
```

#### **Problème de permissions :**
```bash
# Corriger les permissions
sudo chown -R www-data:www-data /var/www/cultureradar
sudo chmod -R 755 /var/www/cultureradar
```

---

## 🔄 **Déploiement Automatique**

### **Configuration GitHub Actions**

Créer `.github/workflows/deploy.yml` :

```yaml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy to server
        uses: appleboy/ssh-action@v0.1.4
        with:
          host: ${{ secrets.HOST }}
          username: ${{ secrets.USERNAME }}
          key: ${{ secrets.KEY }}
          script: |
            cd /var/www/cultureradar
            git pull origin main
            source venv/bin/activate
            pip install -r requirements.txt
            sudo systemctl restart cultureradar
```

---

## 💡 **Optimisations Recommandées**

### **Performance**
- 🖼️ **Images :** Compression WebP + lazy loading
- 📦 **Assets :** Minification CSS/JS
- 🗄️ **Base de données :** Indexation + requêtes optimisées
- 🚀 **CDN :** Cloudflare pour les fichiers statiques

### **Sécurité**
- 🔒 **HTTPS :** HSTS + CSP headers
- 🛡️ **Pare-feu :** UFW + fail2ban
- 🔑 **Secrets :** Variables d'environnement sécurisées
- 📊 **Monitoring :** Logs + alertes

---

## 🎯 **Prochaines Étapes**

1. **Choisir votre option** (serveur personnel ou hébergement)
2. **Configurer le DNS** chez votre registrar
3. **Déployer l'application** selon le guide
4. **Configurer SSL** avec Let's Encrypt
5. **Tester et valider** toutes les fonctionnalités
6. **Mettre en place** le déploiement automatique

---

## 🎉 **Résultat Final**

Votre site CultureRadar sera accessible sur :
- **🌍 URL Publique :** `https://ias-b3-lyon-g5.fr`
- **🔒 Sécurisé :** Certificat SSL automatique
- **📱 Responsive :** Optimisé pour tous les appareils
- **🚀 Performant :** Chargement rapide et fiable

---

*🎯 Votre site CultureRadar sera bientôt accessible sur votre domaine personnalisé !*
