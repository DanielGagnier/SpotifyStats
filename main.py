from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import HTTPException

class Song(BaseModel):
    title: str
    artist: str

app = FastAPI()

songs = [
        {"id": 1, "title": "Song A", "artist": "Artist A"},
        {"id": 2, "title": "Song B", "artist": "Artist B"},
        {"id": 3, "title": "Song C", "artist": "Artist C"},]

@app.get("/")
async def root():
    return {"message": "Hello, World!"}

@app.get("/songs")
async def get_songs(artist_name: str | None = None):
    # This is a placeholder for fetching songs from a database or an external API
    print("During GET:", songs)
    if artist_name is not None:
        song = []
        for target_song in songs:
            if target_song["artist"].lower() == artist_name.lower():
                song.append(target_song)
        return {"songs": song}
    return {"songs": songs}

@app.get("/songs/{song_id}")
async def get_song(song_id: int):
    # This is a placeholder for fetching a specific song by its ID
    song = []

    for target_song in songs:
        if target_song["id"] == song_id:
            song.append(target_song)
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    return {"song": song[0]}

@app.post("/songs")
async def create_song(song: Song):
    # This is a placeholder for creating a new song
    new_song = {"id": max([s["id"] for s in songs]) + 1, "title": song.title, "artist": song.artist}
    songs.append(new_song)
    print("After POST:", songs)
    return {"message": "Song created successfully", "song": new_song}

@app.delete("/songs/{song_id}")
async def delete_song(song_id: int):
    # This is a placeholder for deleting a song by its ID
    song = []

    for target_song in songs:
        if target_song["id"] == song_id:
            song.append(target_song)
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    songs.remove(song[0])
    print("After DELETE:", songs)
    return {"message": "Song deleted successfully"}