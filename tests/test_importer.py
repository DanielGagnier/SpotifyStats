
import json

import pytest

from backend.importer import import_spotify_history
from backend.models import HistoricalImport, Track, ListeningEvent

from sqlalchemy.exc import DataError

# -------------------------
# Test helper functions
# -------------------------

def valid_event():
    return {
        "ts": "2023-01-01T00:27:31Z",
        "ms_played": 225989,
        "spotify_track_uri": "spotify:track:123",
        "master_metadata_track_name": "Test Song",
        "master_metadata_album_artist_name": "Test Artist",
        "master_metadata_album_album_name": "Test Album",
    }


def write_json(tmp_path, data):
    json_file = tmp_path / "history.json"
    json_file.write_text(json.dumps(data), encoding="utf-8")
    return json_file


# -------------------------
# JSON validation tests
# -------------------------

@pytest.mark.parametrize("invalid_data", [
    {"ts": "2023-01-01T00:27:31Z"},
    "not a list",
    123,
    None,
])
def test_rejects_invalid_top_level_data(tmp_path, invalid_data):
    json_file = write_json(tmp_path, invalid_data)

    with pytest.raises(ValueError, match="Expected a list"):
        import_spotify_history(json_file, None, None)


def test_rejects_malformed_json(tmp_path):
    json_file = tmp_path / "history.json"
    json_file.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        import_spotify_history(json_file, None, None)


def test_rejects_non_object_event(tmp_path):
    json_file = write_json(tmp_path, ["not an object"])

    with pytest.raises(ValueError, match="must be an object"):
        import_spotify_history(json_file, None, None)


@pytest.mark.parametrize(
    ("field", "message"),
    [
        ("ms_played", "ms_played"),
        ("ts", "'ts'"),
        ("spotify_track_uri", "spotify_track_uri"),
        ("master_metadata_track_name", "master_metadata_track_name"),
        ("master_metadata_album_artist_name", "master_metadata_album_artist_name"),
    ],
)
def test_rejects_missing_required_fields(tmp_path, field, message):
    event = valid_event()
    event.pop(field)

    json_file = write_json(tmp_path, [event])

    with pytest.raises(ValueError, match=message):
        import_spotify_history(json_file, None, None)


@pytest.mark.parametrize(
    ("field", "bad_value", "message"),
    [
        ("ms_played", "225989", "non-negative integer"),
        ("ms_played", -1, "non-negative integer"),
        ("ms_played", True, "non-negative integer"),
        ("ts", 123, "must be a string"),
        ("ts", "not a timestamp", "valid ISO 8601 timestamp"),
        ("spotify_track_uri", "", "nonempty string"),
        ("spotify_track_uri", "   ", "nonempty string"),
        ("master_metadata_track_name", "", "nonempty string"),
        ("master_metadata_album_artist_name", "", "nonempty string"),
    ],
)
def test_rejects_invalid_field_values(
    tmp_path, field, bad_value, message
):
    event = valid_event()
    event[field] = bad_value

    json_file = write_json(tmp_path, [event])

    with pytest.raises(ValueError, match=message):
        import_spotify_history(json_file, None, None)


# -------------------------
# Database import tests
# -------------------------

def test_imports_track_and_listening_event(db_session, tmp_path, user):
    json_file = write_json(tmp_path, [valid_event()])

    import_spotify_history(json_file, db_session, user.id)

    tracks = db_session.query(Track).all()
    events = db_session.query(ListeningEvent).all()

    assert len(tracks) == 1
    assert len(events) == 1

    assert tracks[0].title == "Test Song"
    assert tracks[0].artist == "Test Artist"
    assert tracks[0].album == "Test Album"
    assert tracks[0].spotify_track_uri == "spotify:track:123"

    assert events[0].track_id == tracks[0].id
    assert events[0].ms_played == 225989


def test_deduplicates_tracks(db_session, tmp_path, user):
    first_event = valid_event()

    second_event = valid_event()
    second_event["ts"] = "2023-01-02T00:27:31Z"
    second_event["ms_played"] = 180000

    json_file = write_json(tmp_path, [first_event, second_event])

    import_spotify_history(json_file, db_session, user.id)

    assert db_session.query(Track).count() == 1
    assert db_session.query(ListeningEvent).count() == 2


def test_reuses_existing_track(db_session, tmp_path, user):
    existing_track = Track(
        spotify_track_uri="spotify:track:123",
        title="Test Song",
        artist="Test Artist",
        album="Test Album",
    )

    db_session.add(existing_track)
    db_session.commit()

    json_file = write_json(tmp_path, [valid_event()])

    import_spotify_history(json_file, db_session, user.id)

    assert db_session.query(Track).count() == 1
    assert db_session.query(ListeningEvent).count() == 1

    event = db_session.query(ListeningEvent).first()
    assert event.track_id == existing_track.id


def test_imports_multiple_tracks(db_session, tmp_path, user):
    first_event = valid_event()

    second_event = valid_event()
    second_event["spotify_track_uri"] = "spotify:track:456"
    second_event["master_metadata_track_name"] = "Another Song"
    second_event["master_metadata_album_artist_name"] = "Another Artist"

    json_file = write_json(tmp_path, [first_event, second_event])

    import_spotify_history(json_file, db_session, user.id)

    tracks = db_session.query(Track).all()
    events = db_session.query(ListeningEvent).all()

    assert len(tracks) == 2
    assert len(events) == 2

    titles = {track.title for track in tracks}
    assert titles == {"Test Song", "Another Song"}


def test_imports_event_without_album(db_session, tmp_path, user):
    event = valid_event()
    event.pop("master_metadata_album_album_name")

    json_file = write_json(tmp_path, [event])

    import_spotify_history(json_file, db_session, user.id)

    track = db_session.query(Track).first()

    assert track is not None
    assert track.album is None


# -------------------------
# Transaction behavior tests
# -------------------------

def test_invalid_import_does_not_modify_database(db_session, tmp_path, user):
    event = valid_event()
    event["ms_played"] = -1

    json_file = write_json(tmp_path, [event])

    with pytest.raises(ValueError):
        import_spotify_history(json_file, db_session, user.id)

    assert db_session.query(Track).count() == 0
    assert db_session.query(ListeningEvent).count() == 0

def test_rolls_back_database_changes_on_import_failure(db_session, tmp_path, user):
    first_event = valid_event()

    second_event = valid_event()
    second_event["spotify_track_uri"] = "spotify:track:456"
    second_event["master_metadata_track_name"] = "Another Song"

    # PostgreSQL INTEGER cannot store a value this large.
    second_event["ms_played"] = 2**40

    json_file = write_json(tmp_path, [first_event, second_event])

    with pytest.raises(DataError):
        import_spotify_history(json_file, db_session, user.id)

    assert db_session.query(Track).count() == 0
    assert db_session.query(ListeningEvent).count() == 0

def test_creates_historical_import_record(tmp_path, db_session, user):
    data = [valid_event(), valid_event()]
    json_file = write_json(tmp_path, data)

    import_spotify_history(json_file, db_session, user.id)

    historical_import = db_session.query(HistoricalImport).filter_by(
        user_id=user.id
    ).first()

    assert historical_import is not None
    assert historical_import.user_id == user.id
    assert historical_import.total_events == 2
    assert historical_import.imported_at is not None

def test_rejects_second_historical_import(tmp_path, db_session, user):
    first_file = write_json(tmp_path, [valid_event()])
    import_spotify_history(first_file, db_session, user.id)

    second_file = tmp_path / "second_history.json"
    second_file.write_text(json.dumps([valid_event()]), encoding="utf-8")

    with pytest.raises(Exception):
        import_spotify_history(second_file, db_session, user.id)

    assert db_session.query(HistoricalImport).filter_by(
        user_id=user.id
    ).count() == 1

    assert db_session.query(ListeningEvent).filter_by(
        user_id=user.id
    ).count() == 1