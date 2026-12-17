import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import models, schemas, crud, auth
from database import engine, get_db
from parser import parse_source


models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Tattoo API", docs_url="/api/docs", redoc_url=None)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# --- Публичные методы ---
@app.post("/api/feedback", status_code=201)
async def submit_feedback(data: schemas.FeedbackIn, db: Session = Depends(get_db)):
    if data.website: return {"status": "ok"}
    crud.create_feedback(db, data)
    return {"status": "ok"}

@app.get("/api/settings")
def get_public_settings(db: Session = Depends(get_db)):
    return crud.get_settings(db)

@app.get("/api/services", response_model=list[schemas.ServiceOut])
def get_public_services(db: Session = Depends(get_db)):
    return crud.list_services(db)

# --- Авторизация ---
@app.post("/api/admin/login")
async def login(data: schemas.LoginIn):
    if data.login != auth.ADMIN_LOGIN or not auth.verify_password(data.password):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    token = auth.create_token(data.login)
    return {"access_token": token, "token_type": "bearer"}

# --- Защищённые методы (Админка) ---
@app.get("/api/admin/feedback", response_model=list[schemas.FeedbackOut])
def get_feedback(status_filter: str | None = None, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    return crud.list_feedback(db, status_filter)

@app.patch("/api/admin/feedback/{fb_id}", response_model=schemas.FeedbackOut)
def process_feedback(fb_id: int, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    fb = crud.mark_processed(db, fb_id)
    if not fb: raise HTTPException(404, "Заявка не найдена")
    return fb

@app.get("/api/admin/settings")
def admin_get_settings(db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    return crud.get_settings(db)

@app.post("/api/admin/settings/address")
def admin_update_address(data: schemas.SettingIn, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    crud.set_setting(db, "address", data.value)
    return {"status": "ok"}

@app.get("/api/admin/services", response_model=list[schemas.ServiceOut])
def admin_get_services(db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    return crud.list_services(db)

@app.post("/api/admin/services", response_model=schemas.ServiceOut)
def admin_create_service(data: schemas.ServiceIn, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    return crud.create_service(db, data)

@app.put("/api/admin/services/{srv_id}", response_model=schemas.ServiceOut)
def admin_update_service(srv_id: int, data: schemas.ServiceIn, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    srv = crud.update_service(db, srv_id, data)
    if not srv: raise HTTPException(404, "Услуга не найдена")
    return srv

@app.delete("/api/admin/services/{srv_id}")
def admin_delete_service(srv_id: int, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    if not crud.delete_service(db, srv_id): raise HTTPException(404, "Услуга не найдена")
    return {"status": "ok"}

@app.post("/api/admin/parse")
async def run_parse(data: schemas.ParseRequest, db: Session = Depends(get_db), _: str = Depends(auth.get_current_admin)):
    items = await parse_source(data.source, data.query, data.region, data.max_pages)
    saved = crud.save_parsed_items(db, items, data.query)
    return {"status": "ok", "found": len(items), "saved": len(saved)}