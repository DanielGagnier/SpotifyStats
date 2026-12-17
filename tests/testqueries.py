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

# print(db.query(Track.title, func.count(ListeningEvent.id)).join(ListeningEvent).group_by(Track.title).all())

# print(db.query(Track.title, func.sum(ListeningEvent.ms_played)).join(ListeningEvent).group_by(Track.title).all())

# print(db.query(Track.title, func.sum(ListeningEvent.ms_played)).join(ListeningEvent).group_by(Track.title).order_by(func.sum(ListeningEvent.ms_played).desc()).all())

# print(
#     db.query(
#         Track.title,
#         Track.artist,
#         func.count(ListeningEvent.id).label("play_count")
#     )
#     .join(ListeningEvent)
#     .group_by(Track.id, Track.title, Track.artist)
#     .order_by(func.count(ListeningEvent.id).desc())
#     .all()
# )

# print(
#     db.query(
#         Track.artist,
#         func.count(ListeningEvent.id)
#     )
#     .join(ListeningEvent)
#     .group_by(Track.artist)
#     .order_by(func.count(ListeningEvent.id).desc())
#     .all()
# )

print(
    db.query(
        func.extract("hour", ListeningEvent.timestamp),
        func.count(ListeningEvent.id)
    )
    .group_by(func.extract("hour", ListeningEvent.timestamp))
    .order_by(func.count(ListeningEvent.id).desc())
    .all()
)