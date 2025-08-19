import pandas as pd
from models import db, Venue, Event
from datetime import datetime, timedelta
import os, requests

def import_mock_csv(path='data/events_mock.csv'):
    """Importe les évènements depuis un CSV mock.

    - Crée un lieu par ville s'il n'existe pas déjà (name="Lieu {city}").
    - Évite les doublons d'évènements (même titre, même date, même lieu).
    """
    df = pd.read_csv(path)
    # Ensure default venue exists per city (idempotent)
    venues_by_city = {}
    for city in df['city'].unique():
        existing = Venue.query.filter_by(name=f'Lieu {city}', city=city).first()
        if existing:
            v = existing
        else:
            v = Venue(name=f'Lieu {city}', city=city, accessible=True, independent=(city.endswith('e')))
            db.session.add(v); db.session.flush()
        venues_by_city[city] = v

    created_count = 0
    for _, row in df.iterrows():
        v = venues_by_city[row['city']]
        starts = datetime.fromisoformat(row['date'])
        # Skip duplicates
        dup = Event.query.filter_by(venueId=v.id, title=row['title']).filter(Event.startsAt==starts).first()
        if dup:
            continue
        e = Event(
            venueId=v.id,
            title=row['title'],
            category=row['category'],
            startsAt=starts,
            price=float(row.get('price', 0.0)),
            source='mock'
        )
        db.session.add(e)
        created_count += 1
    db.session.commit()
    return created_count

def import_openagenda(api_key=None, agenda_uid=None):
    """Importe des événements depuis OpenAgenda.

    Variables d'env recommandées:
      - OPENAGENDA_KEY
      - OPENAGENDA_UID
    """
    api_key = api_key or os.getenv('OPENAGENDA_KEY')
    agenda_uid = agenda_uid or os.getenv('OPENAGENDA_UID')
    if not api_key or not agenda_uid:
        return 0
    url = f"https://api.openagenda.com/v2/events?key={api_key}&agendaUid={agenda_uid}&limit=100"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    data = r.json()
    events = data.get('events') or []
    created = 0
    for ev in events:
        title = (ev.get('title') or {}).get('fr') or ev.get('title') or 'Évènement'
        timings = ev.get('timings') or []
        starts_iso = (timings[0].get('start') if timings else None) or ev.get('date')
        if not starts_iso:
            continue
        try:
            starts = datetime.fromisoformat(starts_iso.replace('Z','+00:00'))
        except Exception:
            # Fallback: try just date
            try:
                starts = datetime.fromisoformat(starts_iso)
            except Exception:
                continue
        locs = ev.get('locations') or []
        city = None
        venue_name = None
        if locs:
            loc = locs[0]
            city = (loc.get('address') or {}).get('city') or loc.get('city') or 'Paris'
            venue_name = loc.get('name') or f'Lieu {city}'
        else:
            city = 'Paris'; venue_name = f'Lieu {city}'
        category = (ev.get('themes') or ['MUSIC'])[0]
        price = 0.0
        try:
            fees = ev.get('conditions') or {}
            price = float(fees.get('price', 0) or 0)
        except Exception:
            price = 0.0
        # Ensure venue exists
        v = Venue.query.filter_by(name=venue_name, city=city).first()
        if not v:
            v = Venue(name=venue_name, city=city, accessible=True, independent=False)
            db.session.add(v); db.session.flush()
        # Deduplicate
        dup = Event.query.filter_by(venueId=v.id, title=title).filter(Event.startsAt==starts).first()
        if dup:
            continue
        e = Event(venueId=v.id, title=title, category=category, startsAt=starts, price=price, source='openagenda')
        db.session.add(e)
        created += 1
    db.session.commit()
    return created
