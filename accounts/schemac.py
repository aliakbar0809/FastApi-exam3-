from .models import *
import datetime
from pydantic import BaseModel, EmailStr

class UserSchemac(BaseModel): 
    username :str
    email : EmailStr
    password : str
    role: str


class LoginSchemac(BaseModel):
    username : str
    password : str  


class NoteSchemac(BaseModel):
    title: str
    description: str
    created_at: datetime.datetime = datetime.datetime.now()