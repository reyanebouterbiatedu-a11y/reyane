# CultureRadar – Starter (Flask + SQLite + Dash)

Site web responsive de recommandations culturelles (B2C/B2B) avec back‑office simple, tableau de bord admin (Dash), rapports mensuels, et intégrations open data (mock inclus).

## 🚀 Lancer en local

```bash
# 1) Créer un environnement
python -m venv .venv && . .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
# 2) Dépendances
pip install -r requirements.txt
# 3) Variables d'environnement
cp .env.example .env  # puis éditer FLASK_SECRET si besoin
# 4) Initialiser la base + données de démo
python app.py --init
# 5) Lancer
python app.py
# Le site: http://127.0.0.1:5000
# Dashboard (admin) : http://127.0.0.1:5000/admin/dashboard
```

## 👤 Comptes de démo
- Admin : `admin@cultureradar.local` / `admin123`
- Utilisateur : `user@demo.local` / `user123`
- Organisateur : `org@demo.local` / `org123`

## 🧩 Fonctions incluses
- Authentification (Flask-Login), rôles **USER / ORG / ADMIN**
- Profil utilisateur : préférences, contraintes, ville
- Import d'événements (mock CSV) + création d'événements par les organisateurs (B2B)
- Recommandations par **géolocalisation**, **préférences**, **contrainte d'accessibilité** et **météo (Open-Meteo)***
- Badge **CultureRadar** pour les lieux/événements indépendants
- Tableau de bord **Dash** : KPIs (utilisateurs, événements, réservations), séries temporelles
- Rapport mensuel : export CSV dans `reports/`
- Structure prête pour intégrer OpenAgenda (endpoint stub) et paiement promo (Stripe – à brancher)

> *L'appel Open-Meteo nécessite Internet. Le site fonctionne même sans, en dégradé.*

## 📦 Structure
```
.
├─ app.py                 # Application Flask (routes + API)
├─ models.py              # Modèles SQLAlchemy
├─ recommendations.py     # Moteur de recommandation
├─ open_data.py           # Import OpenAgenda / Mockaroo
├─ dashboard/
│  └─ dashboard.py        # App Dash montée dans Flask
├─ scripts/
│  └─ monthly_report.py   # Génère un CSV de KPIs mensuels
├─ templates/             # Jinja templates (UI)
├─ static/                # CSS/JS complémentaires
├─ data/events_mock.csv   # Données de démo
├─ requirements.txt
├─ .env.example
└─ README.md
```

## 🔐 Analytics
Ajoute Google Tag Manager dans `templates/partials/gtm.html` (container ID).

## ☁️ Déploiement rapide
- Render.com / Railway.app pour Flask + SQLite/Postgres
- OU : Dockerfile (non fourni ici) + OVH/Infomaniak
