# 🚀 Déploiement Rapide CultureRadar sur ias-b3-lyon-g5.fr

## ⚡ **Déploiement en 5 Minutes avec Render**

### **Étape 1: Créer un Compte Render**
1. Allez sur [render.com](https://render.com)
2. Cliquez sur "Get Started for Free"
3. Créez votre compte (GitHub recommandé)

### **Étape 2: Connecter GitHub**
1. Dans Render, cliquez sur "New +"
2. Sélectionnez "Web Service"
3. Connectez votre repository GitHub CultureRadar

### **Étape 3: Configuration du Service**
```
Name: CultureRadar
Environment: Python 3
Build Command: pip install -r requirements.txt
Start Command: gunicorn wsgi:app
```

### **Étape 4: Variables d'Environnement**
```
FLASK_ENV=production
SECRET_KEY=votre-cle-secrete-2024
DATABASE_URL=sqlite:///cultureradar.db
```

### **Étape 5: Déploiement**
1. Cliquez sur "Create Web Service"
2. Attendez 2-3 minutes
3. Votre site sera accessible sur `https://votre-app.onrender.com`

---

## 🌐 **Configuration du Domaine Personnalisé**

### **Étape 6: Ajouter le Domaine**
1. Dans les paramètres de votre service Render
2. Allez dans "Custom Domains"
3. Ajoutez `ias-b3-lyon-g5.fr`
4. Cliquez sur "Add Domain"

### **Étape 7: Configuration DNS**
Chez votre registrar (OVH, GoDaddy, etc.) :

#### **A-Records :**
```
@     A     76.76.19.76
www   A     76.76.19.76
```

#### **CNAME :**
```
*     CNAME     ias-b3-lyon-g5.fr
```

### **Étape 8: Validation**
1. Attendez 5-10 minutes pour la propagation DNS
2. Vérifiez que `https://ias-b3-lyon-g5.fr` fonctionne
3. Le certificat SSL sera automatiquement généré

---

## 🔧 **Déploiement Automatique**

### **Configuration GitHub Actions**
Le fichier `.github/workflows/deploy.yml` est déjà configuré.

### **Secrets GitHub (Optionnel)**
Si vous voulez déployer manuellement :
1. Allez dans Settings > Secrets and variables > Actions
2. Ajoutez :
   - `RENDER_API_KEY` : Votre clé API Render
   - `RENDER_SERVICE_ID` : ID de votre service

---

## 📱 **Test Final**

### **Vérifications :**
- ✅ `https://ias-b3-lyon-g5.fr` se charge
- ✅ Logo et design s'affichent
- ✅ Navigation fonctionne
- ✅ Formulaires marchent
- ✅ Base de données accessible

### **Test sur Mobile :**
1. Désactivez le WiFi sur votre téléphone
2. Allez sur `https://ias-b3-lyon-g5.fr`
3. Vérifiez que tout fonctionne

---

## 🎯 **Résultat Final**

Votre site CultureRadar sera accessible sur :
- **🌍 URL Publique :** `https://ias-b3-lyon-g5.fr`
- **🔒 Sécurisé :** Certificat SSL automatique
- **📱 Responsive :** Optimisé pour tous les appareils
- **🚀 Performant :** Chargement rapide et fiable

---

## 🆘 **Dépannage Rapide**

### **Site ne se charge pas :**
- Vérifiez la configuration DNS
- Attendez la propagation (peut prendre 24h)
- Vérifiez les logs Render

### **Erreur SSL :**
- Le certificat se génère automatiquement
- Attendez 5-10 minutes après l'ajout du domaine

### **Problème de déploiement :**
- Vérifiez que `requirements.txt` est à jour
- Vérifiez que `wsgi.py` existe
- Regardez les logs de build Render

---

*🎉 Votre site CultureRadar sera bientôt accessible sur votre domaine personnalisé !*
