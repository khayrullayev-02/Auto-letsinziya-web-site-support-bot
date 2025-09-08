#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Database modellari va boshqarish
"""

import os
from datetime import datetime
from sqlalchemy import (
    create_engine, 
    Column, 
    Integer, 
    String, 
    Boolean, 
    DateTime, 
    Text,
    ForeignKey,
    Numeric
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from config import DATABASE_URL

Base = declarative_base()

# Database engine
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class User(Base):
    """Foydalanuvchi modeli"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(String, unique=True, index=True)
    first_name = Column(String)
    last_name = Column(String, nullable=True)
    username = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    language = Column(String, default="uz")  # uz, ru
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Bog'lanishlar
    organizations = relationship("Organization", back_populates="user")
    support_tickets = relationship("SupportTicket", back_populates="user")

class Organization(Base):
    """Tashkilot modeli"""
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Asosiy ma'lumotlar
    name = Column(String, nullable=False)
    inn = Column(String, unique=True, index=True)
    account_number = Column(String)
    director_passport = Column(String)
    
    # Manzil va aloqa
    address = Column(Text)
    phone = Column(String)
    email = Column(String)
    
    # Holat
    status = Column(String, default="pending")  # pending, active, suspended, blocked
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Bog'lanishlar
    user = relationship("User", back_populates="organizations")
    vehicles = relationship("Vehicle", back_populates="organization")
    licenses = relationship("License", back_populates="organization")

class Vehicle(Base):
    """Avtomobil modeli"""
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    
    # Avtomobil ma'lumotlari
    model = Column(String)
    year = Column(Integer)
    color = Column(String)
    license_plate = Column(String, unique=True)
    vin_number = Column(String)
    engine_number = Column(String)
    
    # Texnik ma'lumotlar
    engine_power = Column(String)
    fuel_type = Column(String)
    transmission = Column(String)
    
    # Holat
    status = Column(String, default="active")  # active, maintenance, decommissioned
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Bog'lanishlar
    organization = relationship("Organization", back_populates="vehicles")
    licenses = relationship("License", back_populates="vehicle")

class License(Base):
    """Litsenziya modeli"""
    __tablename__ = "licenses"
    
    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    
    # Litsenziya ma'lumotlari
    license_number = Column(String, unique=True)
    license_type = Column(String)  # putyovka, taxi, cargo, etc.
    issue_date = Column(DateTime)
    expiry_date = Column(DateTime)
    
    # To'lov ma'lumotlari
    amount = Column(Numeric(10, 2))
    payment_status = Column(String, default="pending")  # pending, paid, failed
    payment_date = Column(DateTime, nullable=True)
    
    # Holat
    status = Column(String, default="active")  # active, expired, revoked
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Bog'lanishlar
    organization = relationship("Organization", back_populates="licenses")
    vehicle = relationship("Vehicle", back_populates="licenses")

class SupportTicket(Base):
    """Yordam so'rovi modeli"""
    __tablename__ = "support_tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Ticket ma'lumotlari
    subject = Column(String)
    message = Column(Text)
    status = Column(String, default="open")  # open, in_progress, resolved, closed
    priority = Column(String, default="medium")  # low, medium, high, urgent
    
    # Javob
    response = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Bog'lanishlar
    user = relationship("User", back_populates="support_tickets")

class LoginToken(Base):
    """Login token modeli"""
    __tablename__ = "login_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, unique=True, index=True)
    expires_at = Column(DateTime)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class NotificationSettings(Base):
    """Bildirishnoma sozlamalari"""
    __tablename__ = "notification_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Sozlamalar
    license_expiry_alerts = Column(Boolean, default=True)
    payment_reminders = Column(Boolean, default=True)
    system_notifications = Column(Boolean, default=True)
    marketing_messages = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

def init_db():
    """Database ni ishga tushirish"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database muvaffaqiyatli yaratildi")
    except Exception as e:
        print(f"❌ Database yaratishda xatolik: {e}")
        raise

def get_db_session() -> Session:
    """Database sessiyasini olish"""
    session = SessionLocal()
    try:
        return session
    except Exception as e:
        session.close()
        raise

def get_user_by_telegram_id(telegram_id: str) -> User:
    """Telegram ID bo'yicha foydalanuvchini topish"""
    session = get_db_session()
    try:
        user = session.query(User).filter(User.telegram_id == telegram_id).first()
        return user
    finally:
        session.close()

def create_user(telegram_id: str, first_name: str, last_name: str = None, username: str = None):
    """Yangi foydalanuvchi yaratish"""
    session = get_db_session()
    try:
        user = User(
            telegram_id=telegram_id,
            first_name=first_name,
            last_name=last_name or "",
            username=username or ""
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()

def get_user_organizations(user_id: int):
    """Foydalanuvchi tashkilotlarini olish"""
    session = get_db_session()
    try:
        organizations = session.query(Organization).filter(Organization.user_id == user_id).all()
        return organizations
    finally:
        session.close()

if __name__ == "__main__":
    init_db()