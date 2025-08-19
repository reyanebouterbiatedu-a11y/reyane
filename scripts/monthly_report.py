import os, pandas as pd
from datetime import datetime
from models import db, User, Event, Booking

def generate_monthly_report(out_dir='reports'):
    os.makedirs(out_dir, exist_ok=True)
    month = datetime.utcnow().strftime('%Y-%m')
    users = [{'id':u.id,'email':u.email,'role':u.role} for u in User.query.all()]
    events = [{'id':e.id,'title':e.title,'category':e.category,'date':e.startsAt.date().isoformat()} for e in Event.query.all()]
    bookings = [{'id':b.id,'userId':b.userId,'eventId':b.eventId,'createdAt':b.createdAt.isoformat()} for b in Booking.query.all()]
    pd.DataFrame(users).to_csv(os.path.join(out_dir, f'users_{month}.csv'), index=False)
    pd.DataFrame(events).to_csv(os.path.join(out_dir, f'events_{month}.csv'), index=False)
    pd.DataFrame(bookings).to_csv(os.path.join(out_dir, f'bookings_{month}.csv'), index=False)
    return True
