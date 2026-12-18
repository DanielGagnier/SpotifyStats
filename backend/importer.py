import json

from backend.models import ListeningEvent, Track, HistoricalImport

from datetime import datetime

def import_spotify_history(json_file_path, db, user_id):

    with open(json_file_path, "r") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("Invalid JSON format: Expected a list of listening events.")

    # Validate each listening event
    for event in data:
        if not isinstance(event, dict):
            raise ValueError("Each listening event must be an object.")
        
        if "ms_played" not in event or type(event["ms_played"]) is not int or event["ms_played"] < 0:
            raise ValueError("Invalid listening event: 'ms_played' must be a non-negative integer.")
        if "ts" not in event or not isinstance(event["ts"], str):
            raise ValueError("Invalid listening event: 'ts' must be a string.")
        if "spotify_track_uri" not in event or not isinstance(event["spotify_track_uri"], str) or not event["spotify_track_uri"].strip():
            raise ValueError("Invalid listening event: 'spotify_track_uri' must be a nonempty string.")
        if "master_metadata_track_name" not in event or not isinstance(event["master_metadata_track_name"], str) or not event["master_metadata_track_name"].strip():
            raise ValueError("Invalid listening event: 'master_metadata_track_name' must be a nonempty string.")
        if "master_metadata_album_artist_name" not in event or not isinstance(event["master_metadata_album_artist_name"], str) or not event["master_metadata_album_artist_name"].strip():
            raise ValueError("Invalid listening event: 'master_metadata_album_artist_name' must be a nonempty string.")

        try:
            datetime.fromisoformat(event["ts"].replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("Invalid listening event: 'ts' must be a valid ISO 8601 timestamp.")

    try:
        unique_tracks = {}

        for event in data:
            track_uri = event["spotify_track_uri"]
            if track_uri not in unique_tracks:
                unique_tracks[track_uri] = {
                    "title": event["master_metadata_track_name"],
                    "artist": event["master_metadata_album_artist_name"],
                    "album": event.get("master_metadata_album_album_name"), # album name may not be present in all events
                }

        tracks_by_uri = {}

        for track in db.query(Track).all():
            tracks_by_uri[track.spotify_track_uri] = track

        for uri, track in unique_tracks.items():
            if uri in tracks_by_uri:
                continue
            new_track = Track(
                spotify_track_uri=uri,
                title=track.get("title"),
                artist=track.get("artist"),
                album=track.get("album"),
            )
            tracks_by_uri[uri] = new_track
            db.add(new_track)

        for event in data:
            track_uri = event["spotify_track_uri"]
            track = tracks_by_uri.get(track_uri)

            if track:
                listening_event = ListeningEvent(
                    track=track,
                    timestamp=datetime.fromisoformat(event["ts"].replace("Z", "+00:00")),
                    ms_played=event["ms_played"],
                    user_id=user_id,
                )
                db.add(listening_event)
                
        historical_import = HistoricalImport(
            user_id=user_id,
            total_events=len(data)
        )
        db.add(historical_import)

        db.commit()
    except Exception:
        db.rollback()
        raise