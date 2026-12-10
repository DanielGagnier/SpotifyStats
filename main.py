from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import HTTPException

class Song(BaseModel):
    title: str
    artist: str

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello, World!"}

@app.get("/songs")
async def get_songs(artist_name: str | None = None):
    # This is a placeholder for fetching songs from a database or an external API
    songs = [
        {"id": 1, "title": "Song A", "artist": "Artist A"},
        {"id": 2, "title": "Song B", "artist": "Artist B"},
        {"id": 3, "title": "Song C", "artist": "Artist C"},]
    if artist_name is not None:
        songs = [
            song for song in songs
            if song["artist"].lower() == artist_name.lower()
        ]
    return {"songs": songs}

@app.get("/songs/{song_id}")
async def get_song(song_id: int):
    # This is a placeholder for fetching a specific song by its ID
    song = []

    for target_song in [
        {"id": 1, "title": "Song A", "artist": "Artist A"},
        {"id": 2, "title": "Song B", "artist": "Artist B"},
        {"id": 3, "title": "Song C", "artist": "Artist C"},
    ]:
        if target_song["id"] == song_id:
            song.append(target_song)
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    return {"song": song[0]}
@app.post("/songs")
async def create_song(song: Song):
    # This is a placeholder for creating a new song
    new_song = {"id": 4, "title": song.title, "artist": song.artist}
    return {"message": "Song created successfully", "song": new_song}