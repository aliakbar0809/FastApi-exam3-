from accounts.models import BaseModel
from db_config import engine
from fastapi import FastAPI
import uvicorn
from accounts.views import admin_app




app = FastAPI()


app.include_router(admin_app, prefix='/auth')




if __name__ == '__main__':
    BaseModel.metadata.create_all(bind=engine)
    uvicorn.run("manage:app", host='127.0.0.1', port=8000, reload=True)
