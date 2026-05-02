from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash

db = SessionLocal()

user = User(
    username="admin",
    email="admin@mail.com",
    password=get_password_hash("123"),  # ⚠️ hashed
    is_admin=True
)

db.add(user)
db.commit()
db.close()

print("User created!")