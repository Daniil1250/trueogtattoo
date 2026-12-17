from sqlalchemy import Column, Integer, String, Date, Time, DateTime, Enum, Text
from sqlalchemy.sql import func
from database import Base

class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    phone = Column(String(30), nullable=False)
    call_date = Column(Date, nullable=False)
    call_time = Column(Time, nullable=False)
    purpose = Column(String(120), nullable=False)
    status = Column(Enum("new", "processed", name="feedback_status"), default="new", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)

class Setting(Base):
    __tablename__ = "settings"
    key = Column(String(50), primary_key=True, index=True)
    value = Column(Text, nullable=False)

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False)
    price = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, default=0)


class ParsedItem(Base):
    __tablename__ = "parsed_items"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    price = Column(String(50), nullable=True)
    url = Column(Text, nullable=False)
    location = Column(String(255), nullable=True)
    source = Column(String(50), default="avito")
    query = Column(String(120), nullable=True)  # какой запрос использовался
    created_at = Column(DateTime(timezone=True), server_default=func.now())