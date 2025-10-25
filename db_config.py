from sqlalchemy import create_engine 
from sqlalchemy.orm import sessionmaker



SQL_URL = 'postgresql+psycopg2://postgres:softclub1122@localhost:5432/Note_User'

engine = create_engine(SQL_URL,echo = True)

Sessionlocal = sessionmaker(bind=engine,autoflush=False,autocommit=False)


def get_my_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close() 
    
