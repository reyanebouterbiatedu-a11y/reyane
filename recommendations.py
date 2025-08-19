import math, requests, os
from datetime import datetime
from time import time

CATEGORIES = ['MUSIC','THEATRE','HERITAGE','EXHIBITION','DANCE','MOVIE']

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2*R*math.asin(math.sqrt(a))

def get_weather_score(lat=48.8566, lon=2.3522):
    # Open-Meteo current weather
    try:
        base = os.getenv('OPEN_METEO_BASE', 'https://api.open-meteo.com/v1/forecast')
        url = f"{base}?latitude={lat}&longitude={lon}&current=precipitation,temperature_2m"
        r = requests.get(url, timeout=5)
        cur = r.json().get('current', {})
        precip = cur.get('precipitation', 0)
        # Simple score: less rain => higher score
        return max(0, 1 - min(precip/5, 1))
    except Exception:
        return 0.5

def score_event(event, user_prefs=None, need_accessible=None, lat=None, lon=None):
    score = 0.0
    # Preferences
    if user_prefs and event.category in user_prefs:
        score += 2.0
    # Accessibility
    if need_accessible is not None:
        score += 1.0 if (event.venue.accessible and need_accessible) or (not need_accessible) else 0.0
    # Distance (approximate using city geocoding)
    if lat is not None and lon is not None:
        coords = get_city_coords(getattr(event.venue, 'city', None)) if getattr(event, 'venue', None) else None
        if coords:
            d = haversine_km(lat, lon, coords['lat'], coords['lon'])
            # 0km => +2 ; 25km => +1 ; 50km+ => +0
            distance_score = max(0.0, 2.0 - min(d/25.0, 2.0))
            score += distance_score
    # Weather influence (use user location if provided)
    if lat is not None and lon is not None:
        score += get_weather_score(lat, lon)
    else:
        score += get_weather_score()
    # Price (cheaper => more score)
    score += max(0, 1 - min(event.price/50, 1))
    # Promo boost
    if event.promo:
        score += 0.5
    return score

# --- Weather utilities for UI ---

CITY_WEATHER_CACHE = {}
CITY_WEATHER_TTL_SECONDS = 15 * 60

WEATHER_CODE_MAP = {
    0: ("Ciel dégagé", "☀️"),
    1: ("Plutôt dégagé", "🌤️"),
    2: ("Partiellement nuageux", "⛅"),
    3: ("Couvert", "☁️"),
    45: ("Brouillard", "🌫️"),
    48: ("Brouillard givrant", "🌫️"),
    51: ("Bruine légère", "🌦️"),
    53: ("Bruine", "🌦️"),
    55: ("Bruine forte", "🌧️"),
    56: ("Bruine verglaçante", "🌧️"),
    57: ("Bruine verglaçante forte", "🌧️"),
    61: ("Pluie faible", "🌧️"),
    63: ("Pluie", "🌧️"),
    65: ("Pluie forte", "🌧️"),
    66: ("Pluie verglaçante", "🌧️"),
    67: ("Pluie verglaçante forte", "🌧️"),
    71: ("Neige faible", "🌨️"),
    73: ("Neige", "🌨️"),
    75: ("Neige forte", "🌨️"),
    77: ("Grésil", "🌨️"),
    80: ("Averses faibles", "🌦️"),
    81: ("Averses", "🌦️"),
    82: ("Averses fortes", "🌧️"),
    85: ("Averses de neige", "🌨️"),
    86: ("Averses de neige fortes", "🌨️"),
    95: ("Orage", "⛈️"),
    96: ("Orage avec grêle", "⛈️"),
    99: ("Fort orage avec grêle", "⛈️"),
}

def geocode_city(city: str):
    try:
        base = os.getenv('OPEN_METEO_GEOCODING_BASE', 'https://geocoding-api.open-meteo.com/v1/search')
        url = f"{base}?name={requests.utils.quote(city)}&count=1&language=fr&format=json"
        r = requests.get(url, timeout=5)
        data = r.json()
        results = data.get('results') or []
        if not results:
            return None
        item = results[0]
        return {
            'lat': item.get('latitude'),
            'lon': item.get('longitude'),
            'name': item.get('name'),
            'country': item.get('country_code')
        }
    except Exception:
        return None

def get_city_weather(city: str):
    if not city:
        return None

# --- City geocoding cache ---
CITY_GEO_CACHE = {}
CITY_GEO_TTL_SECONDS = 24 * 60 * 60

def get_city_coords(city: str):
    if not city:
        return None
    key = city.strip().lower()
    now = time()
    row = CITY_GEO_CACHE.get(key)
    if row and (now - row['ts'] < CITY_GEO_TTL_SECONDS):
        return row['data']
    geo = geocode_city(city)
    if not geo:
        return None
    data = {'lat': geo['lat'], 'lon': geo['lon']}
    CITY_GEO_CACHE[key] = {'ts': now, 'data': data}
    return data

def get_transit_status(city: str):
    # Placeholder: in real life, call RATP/transport APIs by city/region
    # We return a simple, friendly status for the demo
    return {
        'label': 'Transports OK',
        'icon': '🚇'
    }
    key = city.strip().lower()
    now = time()
    cached = CITY_WEATHER_CACHE.get(key)
    if cached and (now - cached['ts'] < CITY_WEATHER_TTL_SECONDS):
        return cached['data']
    geo = geocode_city(city)
    if not geo:
        return None
    try:
        base = os.getenv('OPEN_METEO_BASE', 'https://api.open-meteo.com/v1/forecast')
        url = (
            f"{base}?latitude={geo['lat']}&longitude={geo['lon']}"
            f"&current=temperature_2m,precipitation,weather_code&timezone=auto"
        )
        r = requests.get(url, timeout=5)
        cur = r.json().get('current', {})
        code = int(cur.get('weather_code', 0)) if cur.get('weather_code') is not None else 0
        label, icon = WEATHER_CODE_MAP.get(code, ("Conditions inconnues", "❓"))
        data = {
            'temperature': cur.get('temperature_2m'),
            'precipitation': cur.get('precipitation'),
            'weather_code': code,
            'label': label,
            'icon': icon,
            'city': city,
        }
        CITY_WEATHER_CACHE[key] = {'ts': now, 'data': data}
        return data
    except Exception:
        return None
