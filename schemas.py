from pydantic import BaseModel

# Defines the structure and validation rules for API request and response data
class SongResponse(BaseModel):
    model_config = {"from_attributes": True} #Pydantic typically expects dictionary-like data, so we need to tell it to accept ORM models as well.
    id: int
    title: str
    artist: str
    album: str
    release_year: int

class SongCreate(BaseModel):
    title: str
    artist: str
    album: str
    release_year: int