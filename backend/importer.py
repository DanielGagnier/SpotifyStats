import json

from backend.database import SessionLocal
from backend.models import Track

db = SessionLocal()

with open("sample_data/sample_history.json", "r") as f:
    data = json.load(f)

unique_tracks = {}

for event in data:
    track_uri = event["spotify_track_uri"]
    if track_uri not in unique_tracks:
        unique_tracks[track_uri] = {
            "title": event["master_metadata_track_name"],
            "artist": event["master_metadata_album_artist_name"],
            "album": event["master_metadata_album_album_name"],
        }

for uri, track in unique_tracks.items():
    new_track = Track(
        spotify_track_uri=uri,
        title=track.get("title"),
        artist=track.get("artist"),
        album=track.get("album"),
    )
    db.add(new_track)

db.commit()
db.close()