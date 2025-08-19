# 🌐 Déploiement Public de CultureRadar

Ce guide vous explique comment rendre votre site CultureRadar accessible publiquement sur Internet.

## 🚀 **Option 1: Ngrok (Recommandé pour les tests)**

### **Installation et Lancement**

1. **Lancer avec le script automatique :**
   ```bash
   # Double-cliquez sur le fichier
   run_public.bat
   ```

2. **Ou manuellement :**
   ```bash
   # Activer l'environnement virtuel
   venv\Scripts\activate.bat
   
   # Lancer le script
   python run_public.py
   ```

### **Ce qui se passe :**
- ✅ L'application Flask démarre sur `localhost:5000`
- ✅ Ngrok crée un tunnel public sécurisé
- ✅ Vous obtenez une URL publique (ex: `https://abc123.ngrok.io`)
- ✅ N'importe qui peut visiter votre site avec cette URL

### **Avantages :**
- 🆓 **Gratuit** pour un usage personnel
- ⚡ **Instantané** - pas de configuration
- 🔒 **Sécurisé** avec HTTPS automatique
- 📱 **Accessible** depuis n'importe où

### **Limitations :**
- ⏰ L'URL change à chaque redémarrage (version gratuite)
- 📊 Trafic limité sur la version gratuite
- 🏠 Nécessite que votre ordinateur reste allumé

---

## 🌍 **Option 2: Déploiement Permanent (Hébergement)**

### **Services Recommandés :**

#### **A. Render (Gratuit)**
- 🆓 **Gratuit** pour les projets personnels
- 🚀 **Déploiement automatique** depuis GitHub
- 🔒 **HTTPS automatique**
- 📊 **Monitoring inclus**

#### **B. Heroku (Payant mais populaire)**
- 💰 **Payant** mais très fiable
- 🚀 **Déploiement simple**
- 🔧 **Add-ons nombreux**
- 📱 **App mobile de gestion**

#### **C. Railway (Alternative moderne)**
- 🆓 **Gratuit** pour commencer
- 🚀 **Déploiement rapide**
- 🔒 **HTTPS automatique**
- 📊 **Dashboard moderne**

---

## 📋 **Préparation pour le Déploiement Permanent**

### **1. Créer un fichier `requirements.txt`**
```bash
pip freeze > requirements.txt
```

### **2. Créer un fichier `Procfile` (pour Heroku)**
```
web: gunicorn app:app
```

### **3. Installer Gunicorn**
```bash
pip install gunicorn
```

### **4. Configurer les variables d'environnement**
```bash
# Créer un fichier .env
FLASK_ENV=production
SECRET_KEY=votre_cle_secrete_tres_longue
DATABASE_URL=sqlite:///cultureradar.db
```

---

## 🔧 **Configuration Sécurisée**

### **Variables d'environnement importantes :**
```python
# Dans app.py
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///cultureradar.db')
```

### **Sécurité recommandée :**
- 🔑 **SECRET_KEY** : Clé aléatoire de 32+ caractères
- 🗄️ **DATABASE_URL** : URL de base de données sécurisée
- 🌐 **ALLOWED_HOSTS** : Limiter les domaines autorisés
- 🔒 **HTTPS** : Forcer les connexions sécurisées

---

## 📱 **Test de l'Accès Public**

### **Avec Ngrok :**
1. Lancez `run_public.bat`
2. Copiez l'URL publique affichée
3. Partagez-la avec vos amis/famille
4. Testez depuis votre téléphone (désactivez le WiFi)

### **Vérifications :**
- ✅ Le site se charge correctement
- ✅ Les images et CSS s'affichent
- ✅ Les formulaires fonctionnent
- ✅ La navigation est fluide

---

## 🆘 **Dépannage**

### **Problème : "Ngrok not found"**
```bash
pip install pyngrok
```

### **Problème : Port déjà utilisé**
```bash
# Arrêter l'ancien processus
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### **Problème : CORS/Blocage**
- Vérifiez que votre pare-feu autorise ngrok
- Désactivez temporairement l'antivirus

---

## 💡 **Conseils d'Utilisation**

### **Pour les Tests :**
- 🧪 Utilisez **Ngrok** pour les démonstrations rapides
- 📱 Testez sur différents appareils
- 🔄 Partagez l'URL avec vos testeurs

### **Pour la Production :**
- 🚀 Utilisez un **hébergement permanent**
- 🔒 Configurez **HTTPS** et la sécurité
- 📊 Mettez en place le **monitoring**
- 🔄 Configurez le **déploiement automatique**

---

## 🎯 **Prochaines Étapes**

1. **Testez avec Ngrok** pour valider le concept
2. **Choisissez un hébergement** selon vos besoins
3. **Configurez le déploiement automatique**
4. **Mettez en place le monitoring**
5. **Optimisez les performances**

---

*🎉 Votre site CultureRadar est maintenant prêt à être partagé avec le monde !*
