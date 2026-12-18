from backend.database import SessionLocal
from backend.models import User

db = SessionLocal()

user = User()

db.add(user)
db.commit()
db.close()