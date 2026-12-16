import json

from backend.database import SessionLocal
from backend.models import ListeningEvent, Track

from datetime import datetime

db = SessionLocal()

with open("sample_data/sample_history.json", "r") as f:
    data = json.load(f)

# Find the unique tracks in the data and add them to the database
unique_tracks = {}

for event in data:
    track_uri = event["spotify_track_uri"]
    if track_uri not in unique_tracks:
        unique_tracks[track_uri] = {
            "title": event["master_metadata_track_name"],
            "artist": event["master_metadata_album_artist_name"],
            "album": event["master_metadata_album_album_name"],
        }

# for uri, track in unique_tracks.items():
#     new_track = Track(
#         spotify_track_uri=uri,
#         title=track.get("title"),
#         artist=track.get("artist"),
#         album=track.get("album"),
#     )
#     db.add(new_track)

# db.commit()
# db.close()

# Add listening events to the database
tracks_by_uri = {}

for track in db.query(Track).all():
    tracks_by_uri[track.spotify_track_uri] = track

for event in data:
    track_uri = event["spotify_track_uri"]
    track = tracks_by_uri.get(track_uri)

    if track:
        listening_event = ListeningEvent(
            track=track,
            timestamp=datetime.fromisoformat(event["ts"].replace("Z", "+00:00")),
            ms_played=event["ms_played"],
        )
        db.add(listening_event)

db.commit()
db.close()