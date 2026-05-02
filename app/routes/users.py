from fastapi import APIRouter, Depends, HTTPException,UploadFile, File, Request, Form
from sqlalchemy.orm import Session
from ..models import User, Certificate
from ..schemas import UserCreate
from ..database import SessionLocal
from app.auth import get_password_hash,verify_password, create_token
from ..deps import get_db, admin_only
from ..deps import get_current_user
from app.schemas import UserLogin,UserOut, UserUpdate, UserCreateAdmin, CertificateOut
from app.deps import admin_only
import shutil
import os


router = APIRouter()

UPLOAD_DIR = "uploads"

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password),
        is_admin=False
    )
    db.add(new_user)
    db.commit()
    return {"msg": "created"}

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()

    if not db_user:
        raise HTTPException(status_code=400, detail="User not found")

    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = create_token({"id": db_user.id})

    return {"access_token": token}

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()

@router.post("/admin/create-user")
def create_user_admin(
    user: UserCreateAdmin,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only),
):
    new_user = User(
        username=user.username,
        email=user.email,
        password=get_password_hash(user.password),
        is_admin=user.is_admin,
    )

    db.add(new_user)
    db.commit()

    return {"msg": "User created"}

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me")
def update_me(
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.username:
        current_user.username = data.username
    if data.email:
        current_user.email = data.email

    db.commit()
    db.refresh(current_user)

    return {"msg": "Profile updated"}

@router.get("/", response_model=list[UserOut])
def get_all_users(
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only),
):
    return db.query(User).all()

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only),
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"msg": "User deleted"}

@router.put("/{user_id}")
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_only),
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if data.username:
        user.username = data.username
    if data.email:
        user.email = data.email

    db.commit()

    return {"msg": "User updated"}

@router.get("/public", response_model=list[UserOut])
def get_public_users(db: Session = Depends(get_db)):
    return db.query(User).all()

@router.get("/public/{user_id}", response_model=UserOut)
def get_user_detail(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.put("/me/update")
async def update_profile(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    form = await request.form()

    print("FORM DATA:", form)

    username = form.get("username")
    email = form.get("email")
    bio = form.get("bio")
    file = form.get("file")
    skills = form.get("skills")

    if skills is not None:
        current_user.skills = skills

    if username is not None:
        current_user.username = username

    if email is not None:
        current_user.email = email

    if bio is not None:
        current_user.bio = bio

    # HANDLE FILE
    if file:
        file_path = f"uploads/{file.filename}"

        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())

        current_user.image = file_path

    db.commit()
    db.refresh(current_user)

    return {"msg": "Profile updated"}

id="upload-cert-update"
@router.post("/certificates/upload")
async def upload_certificate(
    file: UploadFile = File(...),
    title: str = Form(None),
    year: str = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        # 🔥 generate safe filename
        file_path = f"{UPLOAD_DIR}/{file.filename}"

        # save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # save to DB
        cert = Certificate(
            image=file_path,
            title=title,
            year=year,
            user_id=current_user.id,
        )

        db.add(cert)
        db.commit()
        db.refresh(cert)

        return {"msg": "Uploaded"}

    except Exception as e:
        print("UPLOAD ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/certificates/{user_id}", response_model=list[CertificateOut])
def get_certificates(user_id: int, db: Session = Depends(get_db)):
    return db.query(Certificate).filter(Certificate.user_id == user_id).all()

@router.delete("/certificates/{cert_id}")
def delete_certificate(
    cert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cert = db.query(Certificate).filter(Certificate.id == cert_id).first()

    if not cert:
        raise HTTPException(status_code=404, detail="Not found")

    if cert.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    db.delete(cert)
    db.commit()

    return {"msg": "Deleted"}

@router.put("/certificates/{cert_id}")
async def update_certificate(
    cert_id: int,
    title: str = Form(None),
    year: str = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cert = db.query(Certificate).filter(Certificate.id == cert_id).first()

    if not cert:
        raise HTTPException(status_code=404, detail="Not found")

    if cert.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    if title is not None:
        cert.title = title

    if year is not None:
        cert.year = year

    db.commit()
    db.refresh(cert)

    return {"msg": "Updated"}