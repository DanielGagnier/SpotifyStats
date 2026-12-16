from fastapi import HTTPException
from fastapi import FastAPI, Depends

from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import TestSong
from backend.schemas import SongResponse
from backend.schemas import SongCreate

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello, World!"}

@app.get("/songs", response_model=list[SongResponse])
def get_songs(db: Session = Depends(get_db)):
    songs = db.query(TestSong).all()
    return songs

@app.get("/songs/{song_id}", response_model=SongResponse)
def get_song(song_id: int, db: Session = Depends(get_db)):
    db_song = db.query(TestSong).filter(TestSong.id == song_id).first()
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    return db_song

@app.post("/songs", response_model=SongCreate)
def create_song(song: SongCreate, db: Session = Depends(get_db)):
    db_song = TestSong(**song.model_dump())  # Convert Pydantic model to dictionary and unpack it
    db.add(db_song)
    db.commit()
    db.refresh(db_song)
    return db_song

@app.delete("/songs/{song_id}")
def delete_song(song_id: int, db: Session = Depends(get_db)):
    db_song = db.query(TestSong).filter(TestSong.id == song_id).first()
    if db_song is None:
        raise HTTPException(status_code=404, detail="Song not found")
    db.delete(db_song)
    db.commit()
    return {"message": "Song deleted successfully"}