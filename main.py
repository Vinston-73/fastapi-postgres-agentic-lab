


import random
import string
from fastapi import Depends, FastAPI, Form
from fastapi.responses import RedirectResponse
from sqlalchemy import TIMESTAMP, Column, Integer, String, create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.orm import Session as DBSession
from connection import DB_URL
engine=create_engine(DB_URL)
Session=sessionmaker(autocommit=False,autoflush=False,bind=engine)


def get_db():
    db=Session()
    try:
        yield db
    finally:
        db.close()
        
        
Base=declarative_base()
class urls(Base):
    __tablename__="url_storage"
    id=Column(Integer,primary_key=True,nullable=False)
    new_url=Column(String,nullable=False)
    old_url=Column(String,nullable=False)
    created_at=Column(TIMESTAMP(timezone=True),server_default=text('now()'))
        

Base.metadata.create_all(bind=engine)


app=FastAPI()

@app.post("/search")
async def test(url:str=Form(...),db: DBSession = Depends(get_db)):
    print(url)
    existing_url=(db.query(urls).filter(urls.old_url==url).first())
    if existing_url:
        return {
            "short_url": existing_url.new_url,
            "original_url": existing_url.old_url
        }
    chars = string.ascii_letters + string.digits
    key=''.join(random.choices(chars,k=20))
    new_record=urls(new_url=key,old_url=url)
    db.add(new_record)
    db.commit()
    
    return { url}

@app.get("/{new_code}")
async def redurect(new_code:str,db: DBSession = Depends(get_db)):
    url_record=(db.query(urls).filter(urls.new_url==new_code).first())
    if url_record:
        return RedirectResponse(url=url_record.old_url)