from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    email = Column(String)
    password = Column(String)
    is_admin = Column(Boolean, default=False)
    bio = Column(String, nullable=True)
    image = Column(String, nullable=True)  # profile picture
    skills = Column(String, nullable=True)  # store as comma-separated
    portfolios = relationship("Portfolio", back_populates="owner")


class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True)
    image = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="portfolios")

id="model-cert-update"
class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, index=True)
    image = Column(String)
    title = Column(String)   # NEW
    year = Column(String)    # NEW
    user_id = Column(Integer, ForeignKey("users.id"))