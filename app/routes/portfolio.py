from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
import shutil
from ..models import Portfolio
from ..deps import get_db, get_current_user

router = APIRouter()

@router.post("/upload")
def upload(file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(get_current_user)):
    path = f"app/uploads/{file.filename}"
    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    p = Portfolio(image=path, user_id=user.id)
    db.add(p)
    db.commit()
    return {"msg": "uploaded"}

@router.get("/")
def get_all(db: Session = Depends(get_db)):
    return db.query(Portfolio).all()