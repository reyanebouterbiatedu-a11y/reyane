import os, argparse
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, current_user
from flask_login import login_required
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from models import User, Organization, Venue, Event, Preference, Booking, Wishlist, Review, Payment, Subscription
from recommendations import CATEGORIES, score_event, get_city_weather, get_transit_status
from open_data import import_mock_csv
import pandas as pd

load_dotenv()

app = Flask(__name__)

# Configuration de production
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///cultureradar.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configuration pour la production
if os.environ.get('FLASK_ENV') == 'production':
    app.config['DEBUG'] = False
    app.config['TESTING'] = False
else:
    app.config['DEBUG'] = True
    app.config['TESTING'] = False

# Initialiser SQLAlchemy avec l'app
from models import db
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Ensure database tables exist on startup to avoid "no such table" errors
with app.app_context():
    db.create_all()
    # Auto-import mock events (idempotent) to ensure CSV updates are reflected
    try:
        csv_path = os.path.join(app.root_path, 'data', 'events_mock.csv')
        import_mock_csv(csv_path)
    except Exception:
        pass

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.context_processor
def inject_helpers():
    def event_image(category: str, title: str = None):
        cat = (category or '').upper()
        t = (title or '').lower()
        # Keyword-based picks (more specific than category-only)
        if cat == 'MUSIC':
            if 'jazz' in t:
                return 'https://images.unsplash.com/photo-1511379938547-c1f69419868d?q=80&w=1200&auto=format&fit=crop'
            if 'électro' in t or 'electro' in t or 'dj' in t:
                return 'https://images.unsplash.com/photo-1514525253161-7a46d19cd819?q=80&w=1200&auto=format&fit=crop'
            if 'classique' in t or 'orchestre' in t:
                return 'https://images.unsplash.com/photo-1507838153414-b4b713384a76?q=80&w=1200&auto=format&fit=crop'
            return 'https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?q=80&w=1200&auto=format&fit=crop'
        if cat == 'THEATRE':
            if 'comédie' in t or 'comedie' in t:
                return 'https://images.unsplash.com/photo-1464375117522-1311d6a5b81f?q=80&w=1200&auto=format&fit=crop'
            if 'tragédie' in t or 'tragedie' in t or 'classique' in t:
                return 'https://images.unsplash.com/photo-1518895949257-7621c3c786d7?q=80&w=1200&auto=format&fit=crop'
            if 'impro' in t:
                return 'https://images.unsplash.com/photo-1515165562835-c3b8c8f04a4f?q=80&w=1200&auto=format&fit=crop'
            return 'https://images.unsplash.com/photo-1478476868527-002ae3f3e159?q=80&w=1200&auto=format&fit=crop'
        if cat == 'EXHIBITION':
            if 'photo' in t:
                return 'https://images.unsplash.com/photo-1460353581641-37baddab0fa2?q=80&w=1200&auto=format&fit=crop'
            if 'peinture' in t or 'impressionniste' in t:
                return 'https://images.unsplash.com/photo-1513366884929-f0b3bedfb653?q=80&w=1200&auto=format&fit=crop'
            if 'sculpture' in t or 'design' in t:
                return 'https://images.unsplash.com/photo-1520697222861-9be3a0b0e3fb?q=80&w=1200&auto=format&fit=crop'
            return 'https://images.unsplash.com/photo-1523419409543-a5e549c1ad6b?q=80&w=1200&auto=format&fit=crop'
        if cat == 'DANCE':
            if 'ballet' in t:
                return 'https://images.unsplash.com/photo-1508804185872-d7badad00f7d?q=80&w=1200&auto=format&fit=crop'
            if 'urbaine' in t or 'hip-hop' in t or 'hip hop' in t:
                return 'https://images.unsplash.com/photo-1508804185872-a3d58cb25c99?q=80&w=1200&auto=format&fit=crop'
            if 'battle' in t:
                return 'https://images.unsplash.com/photo-1520975916090-3105956dac38?q=80&w=1200&auto=format&fit=crop'
            return 'https://images.unsplash.com/photo-1503341455253-b2e723bb3dbb?q=80&w=1200&auto=format&fit=crop'
        if cat == 'MOVIE':
            if 'plein air' in t or 'plein-air' in t or 'pleinair' in t:
                return 'https://images.unsplash.com/photo-1463107971871-fbac9ddb920f?q=80&w=1200&auto=format&fit=crop'
            if 'marathon' in t:
                return 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?q=80&w=1200&auto=format&fit=crop'
            return 'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?q=80&w=1200&auto=format&fit=crop'
        if cat == 'HERITAGE':
            if 'visite' in t or 'guidée' in t or 'patrimoine' in t:
                return 'https://images.unsplash.com/photo-1528901166007-3784c7dd3653?q=80&w=1200&auto=format&fit=crop'
            return 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?q=80&w=1200&auto=format&fit=crop'
        # Fallback generic city/culture
        return 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?q=80&w=1200&auto=format&fit=crop'
    return dict(event_image=event_image)

@app.route('/')
def index():
    sample = Event.query.order_by(Event.startsAt.asc()).limit(24).all()
    return render_template('index.html', categories=CATEGORIES, sample_events=sample, city=request.args.get('city'))

@app.route('/events', methods=['GET'])
def events():
    ev_id = request.args.get('id')
    if ev_id:
        e = Event.query.get(int(ev_id))
        weather = None
        try:
            weather = get_city_weather(e.venue.city)
        except Exception:
            weather = None
        # Reviews for this event
        transit = get_transit_status(e.venue.city)
        revs = Review.query.filter_by(eventId=e.id).order_by(Review.createdAt.desc()).all()
        return render_template('events.html', event=e, weather=weather, reviews=revs, transit=transit)
    q = Event.query.order_by(Event.startsAt.asc()).all()
    # Simple filters
    cat = request.args.get('category')
    if cat:
        q = [e for e in q if e.category == cat]
    city = request.args.get('city')
    if city:
        q = [e for e in q if e.venue.city.lower() == city.lower()]
    acc = request.args.get('accessible')
    if acc in ('0','1'):
        need = acc == '1'
        q = [e for e in q if bool(e.venue.accessible) == need]
    # Date range filters
    try:
        from_date = request.args.get('from')
        to_date = request.args.get('to')
        if from_date:
            from_dt = datetime.fromisoformat(from_date)
            q = [e for e in q if e.startsAt.date() >= from_dt.date()]
        if to_date:
            to_dt = datetime.fromisoformat(to_date)
            q = [e for e in q if e.startsAt.date() <= to_dt.date()]
    except Exception:
        pass
    # Distance filter (approximate using city geocoding)
    try:
        lat = float(request.args.get('lat')) if request.args.get('lat') else None
        lon = float(request.args.get('lon')) if request.args.get('lon') else None
        radius = float(request.args.get('radius')) if request.args.get('radius') else None
    except ValueError:
        lat = lon = radius = None
    if lat is not None and lon is not None and radius is not None:
        from recommendations import get_city_coords, haversine_km
        filtered = []
        for e in q:
            coords = get_city_coords(e.venue.city)
            if not coords: continue
            d = haversine_km(lat, lon, coords['lat'], coords['lon'])
            if d <= radius:
                filtered.append(e)
        q = filtered
    return render_template('events.html', events=q)

@app.route('/api/recommend')
@login_required
def recommend():
    evs = Event.query.all()
    prefs = {p.category for p in Preference.query.filter_by(userId=current_user.id).all()}
    need_access = request.args.get('accessible')
    need_access = None if need_access not in ('0','1') else (need_access == '1')
    try:
        lat = float(request.args.get('lat')) if request.args.get('lat') else None
        lon = float(request.args.get('lon')) if request.args.get('lon') else None
    except ValueError:
        lat = lon = None
    scored = [(e, score_event(e, prefs, need_access, lat, lon)) for e in evs]
    ranked = [e for e,_ in sorted(scored, key=lambda t: t[1], reverse=True)]
    return render_template('events.html', events=ranked)

@app.route('/book/<int:event_id>', methods=['POST'])
@login_required
def book(event_id):
    qty = 1
    try:
        qty = max(1, int(request.form.get('qty', '1')))
    except Exception:
        qty = 1
    # Redirect to payment page instead of booking directly
    return redirect(url_for('pay', event_id=event_id, qty=qty))

@app.route('/pay/<int:event_id>', methods=['GET','POST'])
@login_required
def pay(event_id):
    e = Event.query.get_or_404(event_id)
    qty = 1
    try:
        qty = max(1, int(request.args.get('qty', request.form.get('qty','1'))))
    except Exception:
        qty = 1
    total = max(0.0, float(e.price or 0.0)) * qty
    if request.method == 'POST':
        # Mock payment processing
        card = request.form.get('card')
        name = request.form.get('name')
        # Basic validation
        if not card or not name:
            return render_template('pay.html', event=e, qty=qty, total=total, error='Données de paiement incomplètes')
        p = Payment(userId=current_user.id, eventId=e.id, amount=total, status='PAID', provider='mock')
        db.session.add(p)
        for _ in range(qty):
            db.session.add(Booking(userId=current_user.id, eventId=e.id))
        db.session.commit()
        return redirect(url_for('profile'))
    return render_template('pay.html', event=e, qty=qty, total=total)

@app.route('/wishlist/<int:event_id>', methods=['POST'])
@login_required
def wishlist(event_id):
    existing = Wishlist.query.filter_by(userId=current_user.id, eventId=event_id).first()
    if not existing:
        db.session.add(Wishlist(userId=current_user.id, eventId=event_id))
        db.session.commit()
    return redirect(url_for('events', id=event_id))

@app.route('/review/<int:event_id>', methods=['POST'])
@login_required
def review(event_id):
    rating = int(request.form.get('rating', 0))
    comment = request.form.get('comment')
    if 1 <= rating <= 5:
        db.session.add(Review(userId=current_user.id, eventId=event_id, rating=rating, comment=comment))
        db.session.commit()
    return redirect(url_for('events', id=event_id))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        u = User.query.filter_by(email=email).first()
        if not u or not check_password_hash(u.password, password):
            return render_template('login.html', error='Identifiants invalides')
        login_user(u)
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        if User.query.filter_by(email=email).first():
            return 'Email déjà utilisé', 400
        u = User(
            email=email,
            password=generate_password_hash(request.form['password']),
            firstName=request.form.get('firstName'),
            lastName=request.form.get('lastName'),
            city=request.form.get('city'),
            role=request.form.get('role','USER')
        )
        db.session.add(u); db.session.flush()
        # Preferences
        for c in CATEGORIES:
            if request.form.get(f'pref_{c}'):
                db.session.add(Preference(userId=u.id, category=c, weight=1))
        db.session.commit()
        login_user(u)
        return redirect(url_for('index'))
    return render_template('register.html', categories=CATEGORIES)

@app.route('/profile')
@login_required
def profile():
    b = Booking.query.filter_by(userId=current_user.id).all()
    w = Wishlist.query.filter_by(userId=current_user.id).all()
    sub = Subscription.query.filter_by(userId=current_user.id).first()
    return render_template('profile.html', bookings=b, wishes=w, subscription=sub)

@app.route('/pricing')
def pricing():
    plans = [
        {
            'code': 'FREE', 'name': 'Gratuit', 'price': 0,
            'features': ['Découverte d’événements', 'Carte interactive', 'Alertes météo basiques']
        },
        {
            'code': 'FREEMIUM', 'name': 'Freemium', 'price': 4.99,
            'features': ['Recommandations personnalisées', 'Wishlist illimitée', 'Notifications e‑mail']
        },
        {
            'code': 'PREMIUM', 'name': 'Premium', 'price': 9.99,
            'features': ['Priorité sur promos', 'Rapports mensuels perso', 'Support prioritaire']
        },
    ]
    return render_template('pricing.html', plans=plans)

@app.route('/subscribe/<plan>', methods=['POST'])
@login_required
def subscribe(plan):
    plan = plan.upper()
    if plan not in ('FREE', 'FREEMIUM', 'PREMIUM'):
        return redirect(url_for('pricing'))
    sub = Subscription.query.filter_by(userId=current_user.id).first()
    if not sub:
        sub = Subscription(userId=current_user.id, plan=plan)
        db.session.add(sub)
    else:
        sub.plan = plan
    db.session.commit()
    return redirect(url_for('profile'))

@app.route('/b2b', methods=['GET','POST'])
@login_required
def b2b():
    if current_user.role != 'ORG':
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form['title']
        category = request.form['category']
        startsAt = datetime.fromisoformat(request.form['startsAt'])
        price = float(request.form.get('price', 0))
        city = request.form['city']
        accessible = request.form['accessible']=='1'
        independent = request.form['independent']=='1'
        promote = request.form.get('promote')=='1'
        # ensure venue
        v = Venue.query.filter_by(city=city, name=f'Lieu {city}').first()
        if not v:
            v = Venue(name=f'Lieu {city}', city=city, accessible=accessible, independent=independent)
            db.session.add(v); db.session.flush()
        e = Event(venueId=v.id, title=title, category=category, startsAt=startsAt, price=price, source='b2b', promo=promote)
        db.session.add(e); db.session.commit()
        return redirect(url_for('events', id=e.id))
    return render_template('b2b.html', categories=CATEGORIES)

@app.route('/admin')
@login_required
def admin():
    if current_user.role != 'ADMIN': return redirect(url_for('index'))
    return render_template('admin.html')

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'ADMIN': return redirect(url_for('index'))
    return redirect('/admin/dashboard/')

@app.route('/admin/generate-report', methods=['POST'])
@login_required
def generate_report():
    if current_user.role != 'ADMIN': return redirect(url_for('index'))
    from scripts.monthly_report import generate_monthly_report
    ok = generate_monthly_report()
    return redirect(url_for('admin'))

@app.route('/admin/import-mock', methods=['POST'])
@login_required
def admin_import_mock():
    if current_user.role != 'ADMIN': return redirect(url_for('index'))
    try:
        csv_path = os.path.join(app.root_path, 'data', 'events_mock.csv')
        created = import_mock_csv(csv_path)
    except Exception as e:
        # In a real app: flash error. Here we keep it simple.
        created = 0
    return redirect(url_for('admin'))

@app.route('/admin/reimport-mock', methods=['POST'])
@login_required
def admin_reimport_mock():
    if current_user.role != 'ADMIN': return redirect(url_for('index'))
    try:
        # Delete previous mock events only
        Event.query.filter_by(source='mock').delete()
        db.session.commit()
        csv_path = os.path.join(app.root_path, 'data', 'events_mock.csv')
        created = import_mock_csv(csv_path)
    except Exception:
        created = 0
    return redirect(url_for('admin'))

@app.route('/admin/import-openagenda', methods=['POST'])
@login_required
def admin_import_openagenda():
    if current_user.role != 'ADMIN': return redirect(url_for('index'))
    from open_data import import_openagenda
    try:
        created = import_openagenda()
    except Exception:
        created = 0
    return redirect(url_for('admin'))

@app.route('/api/weather')
def api_weather():
    city = request.args.get('city')
    if not city:
        return jsonify({'error': 'city required'}), 400
    try:
        data = get_city_weather(city)
    except Exception:
        data = None
    if not data:
        return '', 204
    return jsonify(data)

# --- Map endpoints ---
@app.route('/map')
def map_view():
    return render_template('map.html')

# Simple in-memory cache for geo features to speed up map loads
EVENTS_GEO_TTL_SECONDS = 300
events_geo_cache = {'ts': 0, 'data': None}

@app.route('/api/events_geo')
def api_events_geo():
    global events_geo_cache
    from time import time
    now = time()
    if events_geo_cache['data'] is not None and (now - events_geo_cache['ts'] < EVENTS_GEO_TTL_SECONDS):
        return jsonify(events_geo_cache['data'])
    from recommendations import get_city_coords
    evs = Event.query.order_by(Event.startsAt.asc()).all()
    features = []
    city_cache = {}
    for e in evs:
        city = e.venue.city
        if city not in city_cache:
            geo = get_city_coords(city)
            city_cache[city] = geo
        geo = city_cache[city]
        if not geo or geo.get('lat') is None:
            continue
        features.append({
            'id': e.id,
            'title': e.title,
            'category': e.category,
            'price': e.price,
            'startsAt': e.startsAt.isoformat(),
            'city': city,
            'venue': e.venue.name,
            'lat': geo['lat'],
            'lon': geo['lon'],
            'url': url_for('events', id=e.id)
        })
    data = {'events': features}
    events_geo_cache = {'ts': now, 'data': data}
    return jsonify(data)

# Mount Dash (needs app context for DB queries in provider)
from dashboard.dashboard import mount_dash
def provider():
    users = pd.DataFrame([{'id':u.id,'email':u.email,'role':u.role} for u in User.query.all()])
    events = pd.DataFrame([{'id':e.id,'title':e.title,'startsAt':e.startsAt} for e in Event.query.all()])
    bookings = pd.DataFrame([{'id':b.id,'createdAt':b.createdAt} for b in Booking.query.all()])
    if events.empty: events = pd.DataFrame({'startsAt':[]})
    if bookings.empty: bookings = pd.DataFrame({'createdAt':[]})
    return users, events, bookings
with app.app_context():
    mount_dash(app, provider)

def init_db(app):
    with app.app_context():
        db.drop_all(); db.create_all()
        # demo users
        admin = User(email=os.getenv('ADMIN_EMAIL','admin@cultureradar.local'),
                     password=generate_password_hash(os.getenv('ADMIN_PASSWORD','admin123')),
                     role='ADMIN', firstName='Admin', lastName='User', city='Paris')
        user = User(email='user@demo.local', password=generate_password_hash('user123'),
                    role='USER', firstName='Jeanne', lastName='Martin', city='Lyon')
        org = User(email='org@demo.local', password=generate_password_hash('org123'),
                   role='ORG', firstName='Luc', lastName='Durand', city='Paris')
        db.session.add_all([admin, user, org]); db.session.commit()
        # mock data
        import_mock_csv()
        # default preferences for demo user
        db.session.add(Preference(userId=user.id, category='MUSIC', weight=2))
        db.session.add(Preference(userId=user.id, category='EXHIBITION', weight=1))
        db.session.commit()
        print('DB initialisée avec données de démo.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--init', action='store_true', help='Réinitialiser la base et importer des données de démo')
    args = parser.parse_args()
    app = create_app()
    if args.init:
        init_db(app)
    app.run(debug=True)
