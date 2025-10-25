import uuid
from sqlalchemy import String,Integer,Text,Date,ForeignKey,DateTime,Column,Enum as SAEnum
from sqlalchemy.orm import DeclarativeBase,relationship
from datetime import datetime
from enum import Enum

class BaseModel(DeclarativeBase):
    pass


class AdminUserModel(Enum):

    ADMIN = "admin"
    USER = "user"



class UserModel(BaseModel):
    __tablename__ = "users"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    username = Column(String(100),unique=True)
    email = Column(String(100),nullable=False,unique=True)
    password = Column(String,nullable=False)
    role = Column(SAEnum(AdminUserModel), default=AdminUserModel.USER)

    session = relationship("SessionModel",back_populates="user")
    notes = relationship("NotesModel",back_populates="notes")


    def __repr__(self):
        return self.username
    


class SessionModel(BaseModel):
    __tablename__= "sessions_table"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    token = Column(String, unique=True, nullable=False,default=str(uuid.uuid4()))
    created_at = Column(DateTime, default=datetime.now)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    user = relationship("UserModel", back_populates="session")



class NotesModel(BaseModel):
    __tablename__ = "notebook"

    id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    title = Column(String(100)) 
    description = Column(Text,nullable=False)
    user_id = Column(Integer,ForeignKey("users.id"),unique=True)
    created_at = Column(DateTime,default=datetime.now)

    notes = relationship("UserModel",back_populates="notes")

    def __repr__(self):
        return self.title