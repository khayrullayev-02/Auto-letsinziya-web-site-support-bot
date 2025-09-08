#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Konfiguratsiya fayli
"""

import os
from typing import Optional
from dotenv import load_dotenv

# .env faylni yuklash
load_dotenv()

# Telegram Bot konfiguratsiyasi
TELEGRAM_BOT_TOKEN: Optional[str] = os.getenv("TELEGRAM_BOT_TOKEN")

# Database konfiguratsiyasi
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///avtolitsenziya.db")
PGDATABASE: Optional[str] = os.getenv("PGDATABASE")
PGHOST: Optional[str] = os.getenv("PGHOST")
PGPORT: Optional[str] = os.getenv("PGPORT")
PGUSER: Optional[str] = os.getenv("PGUSER")
PGPASSWORD: Optional[str] = os.getenv("PGPASSWORD")

# Web app konfiguratsiyasi
WEBAPP_URL: str = os.getenv("WEBAPP_URL", "https://e-mchj.uz")
API_BASE_URL: str = os.getenv("API_BASE_URL", "https://api.e-mchj.uz")

# JWT konfiguratsiyasi
JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "your-secret-key-here")
JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", 15))

# my.gov.uz API konfiguratsiyasi
MYGOV_API_URL: str = "https://api.my.gov.uz/v2"
MYGOV_API_KEY: Optional[str] = os.getenv("MYGOV_API_KEY")

# To'lov tizimlari
PAYME_MERCHANT_ID: Optional[str] = os.getenv("PAYME_MERCHANT_ID")
PAYME_SECRET_KEY: Optional[str] = os.getenv("PAYME_SECRET_KEY")
CLICK_MERCHANT_ID: Optional[str] = os.getenv("CLICK_MERCHANT_ID")
CLICK_SECRET_KEY: Optional[str] = os.getenv("CLICK_SECRET_KEY")

# Cache (Redis) konfiguratsiyasi
REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Logging konfiguratsiyasi
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE: str = os.getenv("LOG_FILE", "avtolitsenziya.log")

# Xavfsizlik
ALLOWED_HOSTS: list = ["localhost", "127.0.0.1", "*.replit.dev", "*.repl.co"]
CORS_ORIGINS: list = ["http://localhost:3000", "https://*.replit.dev", "https://*.repl.co"]

# Fayl yuklash
MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
ALLOWED_FILE_TYPES: list = [".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"]
UPLOAD_FOLDER: str = "uploads"

# E-Imzo konfiguratsiyasi
EIMZO_API_URL: str = "https://eimzo.uz/api"
EIMZO_SECRET_KEY: Optional[str] = os.getenv("EIMZO_SECRET_KEY")

# Bot sozlamalari
BOT_NAME: str = "AvtoLitsenziya Pro Bot"
BOT_USERNAME: str = "@emchj_bot"
SUPPORT_CHAT_ID: Optional[str] = os.getenv("SUPPORT_CHAT_ID")
ADMIN_USER_IDS: list = [int(x) for x in os.getenv("ADMIN_USER_IDS", "").split(",") if x.strip()]

# Rate limiting
MAX_REQUESTS_PER_MINUTE: int = int(os.getenv("MAX_REQUESTS_PER_MINUTE", 30))
MAX_REQUESTS_PER_HOUR: int = int(os.getenv("MAX_REQUESTS_PER_HOUR", 500))

def validate_config():
    """Konfiguratsiyani tekshirish"""
    errors = []
    
    if not TELEGRAM_BOT_TOKEN:
        errors.append("TELEGRAM_BOT_TOKEN o'rnatilmagan")
    
    if not DATABASE_URL:
        errors.append("DATABASE_URL o'rnatilmagan")
    
    if not JWT_SECRET_KEY or JWT_SECRET_KEY == "your-secret-key-here":
        errors.append("JWT_SECRET_KEY xavfsiz qiymatga o'rnatilmagan")
    
    if errors:
        raise ValueError("Konfiguratsiya xatoliklari:\n" + "\n".join(f"- {error}" for error in errors))

if __name__ == "__main__":
    try:
        validate_config()
        print("✅ Konfiguratsiya tekshiruvdan o'tdi")
    except ValueError as e:
        print(f"❌ Konfiguratsiya xatoligi: {e}")
