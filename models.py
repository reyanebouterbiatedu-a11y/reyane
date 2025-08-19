from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), default='USER')  # USER | ORG | ADMIN
    firstName = db.Column(db.String(80))
    lastName = db.Column(db.String(80))
    city = db.Column(db.String(120))
    preferences = db.relationship('Preference', backref='user', lazy=True)
    bookings = db.relationship('Booking', backref='user', lazy=True)

    # Flask-Login
    @property
    def is_authenticated(self): return True
    @property
    def is_active(self): return True
    @property
    def is_anonymous(self): return False
    def get_id(self): return str(self.id)

class Organization(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    ownerId = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    venues = db.relationship('Venue', backref='organization', lazy=True)

class Venue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    organizationId = db.Column(db.Integer, db.ForeignKey('organization.id'), nullable=True)
    name = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(120), nullable=False)
    accessible = db.Column(db.Boolean, default=False)
    independent = db.Column(db.Boolean, default=False)
    events = db.relationship('Event', backref='venue', lazy=True)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    venueId = db.Column(db.Integer, db.ForeignKey('venue.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    startsAt = db.Column(db.DateTime, nullable=False)
    endsAt = db.Column(db.DateTime, nullable=True)
    price = db.Column(db.Float, default=0.0)
    promo = db.Column(db.Boolean, default=False)
    source = db.Column(db.String(50))

class Preference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    weight = db.Column(db.Integer, default=1)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    eventId = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)
    event = db.relationship('Event')

class Wishlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    eventId = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)
    event = db.relationship('Event')

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    eventId = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.String(1000))
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)
    event = db.relationship('Event')

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    eventId = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='PENDING')  # PENDING | PAID | FAILED
    provider = db.Column(db.String(50), default='mock')
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)
    event = db.relationship('Event')

class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    plan = db.Column(db.String(20), nullable=False, default='FREE')  # FREE | FREEMIUM | PREMIUM
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)
