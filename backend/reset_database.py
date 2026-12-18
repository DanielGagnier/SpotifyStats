from backend.database import engine
from backend.models import Base

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)