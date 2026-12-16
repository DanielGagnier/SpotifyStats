from backend.database import SessionLocal
from backend.models import Track, ListeningEvent
from sqlalchemy import func

db = SessionLocal()

#print(db.query(func.count(ListeningEvent.id)).scalar())

# SELECT tracks.title, COUNT(listening_events.id)
# FROM tracks
# JOIN listening_events
#     ON tracks.id = listening_events.track_id
# GROUP BY tracks.title;

print(db.query(Track.title, func.count(ListeningEvent.id)).join(ListeningEvent).group_by(Track.title).all())

print(db.query(Track.title, func.sum(ListeningEvent.ms_played)).join(ListeningEvent).group_by(Track.title).all())

print(db.query(Track.title, func.sum(ListeningEvent.ms_played)).join(ListeningEvent).group_by(Track.title).order_by(func.sum(ListeningEvent.ms_played).desc()).all())