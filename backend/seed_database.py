from backend.database import SessionLocal
from backend.models import TestSong

db = SessionLocal()

song = TestSong(
    title="Blinding Lights",
    artist="The Weeknd",
    album="After Hours",
    release_year=2020
)

db.add(song)
db.commit()
db.close()