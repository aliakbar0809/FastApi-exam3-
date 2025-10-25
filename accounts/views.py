import uuid
from fastapi import APIRouter, Depends, Response, Request, HTTPException,status
from .schemac import *
from sqlalchemy.orm import Session
from db_config import get_my_db
from .helpers import *
from .models import UserModel,NotesModel
from .premission import is_autheticated

admin_app = APIRouter()



@admin_app.post("/register")
async def register_view(user_data:UserSchemac,db:Session = Depends(get_my_db)):
    hashed_password = hash_password(user_data.password)
    user =  UserModel(username = user_data.username,email=user_data.email,password=hashed_password,role=user_data.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return f'Регистрация успешна!'



@admin_app.post("/login")
async def login_view(user_data:LoginSchemac, response:Response, db:Session = Depends(get_my_db)):
    user = authenticate(user_data.username,user_data.password)
    if not user:
        raise HTTPException(status_code=400, detail='Этот пользователь незарегистрирован')

    token = str(uuid.uuid4())
    session = db.query(SessionModel).filter(SessionModel.user_id == user.id).first()
    if session:
        session.token = token 
    else:
        session = SessionModel(token=token, user_id=user.id)
        db.add(session)

    db.commit()
    response.set_cookie(key="session_token", value=token, httponly=True)
    return {"message": "Вы успешно залогинились"}






@admin_app.post("/logout",dependencies=[Depends(is_autheticated)])
async def logout_view(response:Response,request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_token")

    if session_key:
        session = db.query(SessionModel).filter(SessionModel.token == session_key).first()
        if session:
            db.delete(session)
            db.commit()
        response.delete_cookie(key="session_token")

    return f'Вы успешно вышли '





@admin_app.get("/admin-only",dependencies=[Depends(is_autheticated)])
async def admin_only_view(current_user:UserModel = Depends(is_autheticated)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для администраторов.")
    return f'Добро пожаловать, администратор {current_user.username}!'





@admin_app.get("/notes_list_admin",dependencies=[Depends(is_autheticated)])
async def get_notes_view(current_user:UserModel = Depends(is_autheticated), db:Session = Depends(get_my_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для администраторов.")
    notes = db.query(NotesModel).all()
    return notes



@admin_app.post("/create_note",dependencies=[Depends(is_autheticated)])
async def create_note_view(note_data:NoteSchemac,current_user:UserModel = Depends(is_autheticated), db:Session = Depends(get_my_db)):
    note = NotesModel(title=note_data.title,description=note_data.description,created_at=note_data.created_at,user_id=current_user.id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note




@admin_app.get("/my_notes",dependencies=[Depends(is_autheticated)])
async def my_notes_view(current_user:UserModel = Depends(is_autheticated), db:Session = Depends(get_my_db)):
    notes = db.query(NotesModel).filter(NotesModel.user_id == current_user.id).all()
    if not notes:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Вы еще не создали заметки!")
    return notes



@admin_app.get("/my_notes/{note_id}",dependencies=[Depends(is_autheticated)])
async def get_single_note_view(note_id:int,current_user:UserModel = Depends(is_autheticated), db:Session = Depends(get_my_db)):
    note = db.query(NotesModel).filter(NotesModel.id == note_id, NotesModel.user_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Заметка не найдена.")
    return note



@admin_app.put("/admin-notes-update/{note_id}",dependencies=[Depends(is_autheticated)])
async def update_note_view(note_id:int,note_data:NoteSchemac,current_user:UserModel = Depends(is_autheticated),db:Session = Depends(get_my_db)):
    note = db.query(NotesModel).filter(NotesModel.id == note_id, NotesModel.user_id == current_user.id).first()
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для администраторов.")
    if not note:
        raise HTTPException(status_code=404, detail="Заметка не найдена.")
    note.title = note_data.title
    note.description = note_data.description
    note.created_at = note_data.created_at
    db.commit()
    db.refresh(note)
    return note



@admin_app.delete("/admin-notes-delete/{note_id}",dependencies=[Depends(is_autheticated)])
async def delete_note_view(note_id:int,current_user:UserModel = Depends(is_autheticated ),db:Session = Depends(get_my_db)):
    note = db.query(NotesModel).filter(NotesModel.id == note_id, NotesModel.user_id == current_user.id).first()
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Доступ запрещен. Только для администраторов.")
    if not note:
        raise HTTPException(status_code=404, detail="Заметка не найдена.")
    db.delete(note)
    db.commit()
    return {"detail": "Заметка успешно удалена."}