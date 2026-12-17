from sqlalchemy.orm import Session
from datetime import datetime, timezone
import models, schemas

# --- Заявки ---
def create_feedback(db: Session, data: schemas.FeedbackIn) -> models.Feedback:
    fb = models.Feedback(
        name=data.name, phone=data.phone, call_date=data.call_date,
        call_time=data.call_time, purpose=data.purpose, status="new",
    )
    db.add(fb); db.commit(); db.refresh(fb)
    return fb

def list_feedback(db: Session, status: str | None = None):
    q = db.query(models.Feedback)
    if status in ("new", "processed"):
        q = q.filter(models.Feedback.status == status)
    return q.order_by(models.Feedback.created_at.desc()).all()

def mark_processed(db: Session, fb_id: int):
    fb = db.query(models.Feedback).filter(models.Feedback.id == fb_id).first()
    if not fb: return None
    fb.status = "processed"
    fb.processed_at = datetime.now(timezone.utc)
    db.commit(); db.refresh(fb)
    return fb

# --- Настройки (Адрес) ---
def get_settings(db: Session):
    return {s.key: s.value for s in db.query(models.Setting).all()}

def set_setting(db: Session, key: str, value: str):
    st = db.query(models.Setting).filter(models.Setting.key == key).first()
    if st:
        st.value = value
    else:
        st = models.Setting(key=key, value=value)
        db.add(st)
    db.commit()
    return st

# --- Услуги (Прайс) ---
def list_services(db: Session):
    return db.query(models.Service).order_by(models.Service.sort_order, models.Service.id).all()

def create_service(db: Session, data: schemas.ServiceIn):
    srv = models.Service(**data.dict())
    db.add(srv); db.commit(); db.refresh(srv)
    return srv

def update_service(db: Session, srv_id: int, data: schemas.ServiceIn):
    srv = db.query(models.Service).filter(models.Service.id == srv_id).first()
    if not srv: return None
    for k, v in data.dict().items():
        setattr(srv, k, v)
    db.commit(); db.refresh(srv)
    return srv

def delete_service(db: Session, srv_id: int):
    srv = db.query(models.Service).filter(models.Service.id == srv_id).first()
    if not srv: return None
    db.delete(srv); db.commit()
    return True

def save_parsed_items(db: Session, items: list[dict], query: str):
    saved = []
    for item in items:
        existing = db.query(models.ParsedItem).filter(
            models.ParsedItem.url == item["url"]
        ).first()
        if existing:
            continue  # не дублируем
        pi = models.ParsedItem(
            title=item["title"],
            price=item.get("price"),
            url=item["url"],
            location=item.get("location"),
            source=item.get("source", "avito"),
            query=query,
        )
        db.add(pi)
        saved.append(pi)
    db.commit()
    return saved

def list_parsed_items(db: Session, query: str | None = None):
    q = db.query(models.ParsedItem)
    if query:
        q = q.filter(models.ParsedItem.query == query)
    return q.order_by(models.ParsedItem.created_at.desc()).all()

def clear_parsed_items(db: Session):
    db.query(models.ParsedItem).delete()
    db.commit()