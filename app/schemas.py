from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    is_admin: bool
    bio: str | None = None
    image: str | None = None
    skills: str | None = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str

class PortfolioOut(BaseModel):
    id: int
    image: str
    user_id: int

    class Config:
        orm_mode = True

class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdate(BaseModel):
    username: str | None = None
    email: str | None = None

class UserCreateAdmin(BaseModel):
    username: str
    email: str
    password: str
    is_admin: bool = False

id="schema-cert-update"
class CertificateOut(BaseModel):
    id: int
    image: str
    title: str | None = None
    year: str | None = None

    class Config:
        from_attributes = True