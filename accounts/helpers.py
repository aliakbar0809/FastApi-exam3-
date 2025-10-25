from passlib.hash import pbkdf2_sha256
from fastapi import HTTPException
from db_config import get_my_db
from .models import UserModel



def hash_password(password:str):
    password_hash = pbkdf2_sha256.hash(password)
    return password_hash


def verify_password(password:str,password_hash:str):
    return pbkdf2_sha256.verify(password,password_hash)




def authenticate(username:str,password:str):
    session = get_my_db()
    db = next(session)
    user = db.query(UserModel).filter(UserModel.username==username).first()
    if user:
        is_correct_password = verify_password(password, user.password)
        if is_correct_password:
            db.close()
            return user
        db.close()
    return None
