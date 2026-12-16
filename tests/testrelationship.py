from backend.database import SessionLocal
from backend.models import Track, ListeningEvent
from datetime import datetime

db = SessionLocal()

track = Track(
    title="Blinding Lights",
    artist="The Weeknd",
    album="After Hours"
)

track2 = Track(
    title="Kidding Me",
    artist="Migos",
    album="No Label 2"
)

listening_event = ListeningEvent(
    track=track,
    timestamp=datetime.now(),
    ms_played=200000
)

listening_event2 = ListeningEvent(
    track=track2,
    timestamp=datetime.now(),
    ms_played=150000
)

db.add(track)
db.add(track2)
db.add(listening_event)
db.add(listening_event2)
db.commit()
db.close()