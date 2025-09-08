#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Autentifikatsiya va JWT token boshqarish
"""

import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from passlib.hash import bcrypt
from config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRE_MINUTES

def create_access_token(data: Dict[Any, Any], expires_delta: Optional[timedelta] = None) -> str:
    """JWT access token yaratish"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    
    try:
        encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    except Exception as e:
        raise ValueError(f"Token yaratishda xatolik: {e}")

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """JWT token ni tekshirish"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None  # Token muddati tugagan
    except jwt.InvalidTokenError:
        return None  # Noto'g'ri token

def create_password_hash(password: str) -> str:
    """Parolni hash qilish"""
    return bcrypt.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    """Parolni tekshirish"""
    return bcrypt.verify(password, hashed_password)

def generate_login_token(user_id: int) -> str:
    """Login uchun maxsus token yaratish"""
    data = {
        "user_id": user_id,
        "type": "login",
        "single_use": True
    }
    return create_access_token(data, expires_delta=timedelta(minutes=15))

def verify_login_token(token: str) -> Optional[int]:
    """Login tokenni tekshirish va foydalanuvchi ID ni qaytarish"""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "login":
        return payload.get("user_id")
    
    return None

def create_organization_verification_token(org_id: int, inn: str) -> str:
    """Tashkilot tasdiqlash uchun token yaratish"""
    data = {
        "org_id": org_id,
        "inn": inn,
        "type": "org_verification"
    }
    return create_access_token(data, expires_delta=timedelta(hours=24))

def verify_organization_token(token: str) -> Optional[Dict[str, Any]]:
    """Tashkilot tokenini tekshirish"""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "org_verification":
        return {
            "org_id": payload.get("org_id"),
            "inn": payload.get("inn")
        }
    
    return None

def create_api_key(user_id: int, organization_id: int) -> str:
    """API kalit yaratish (uzoq muddatli)"""
    data = {
        "user_id": user_id,
        "org_id": organization_id,
        "type": "api_key"
    }
    return create_access_token(data, expires_delta=timedelta(days=365))

def verify_api_key(api_key: str) -> Optional[Dict[str, Any]]:
    """API kalitni tekshirish"""
    payload = verify_token(api_key)
    
    if payload and payload.get("type") == "api_key":
        return {
            "user_id": payload.get("user_id"),
            "org_id": payload.get("org_id")
        }
    
    return None

class AuthManager:
    """Autentifikatsiya menejer klassi"""
    
    @staticmethod
    def authenticate_user(telegram_id: str) -> Optional[str]:
        """Foydalanuvchini autentifikatsiya qilish"""
        from database import get_user_by_telegram_id
        
        user = get_user_by_telegram_id(telegram_id)
        if user and bool(user.is_active):
            return generate_login_token(int(user.id))
        
        return None
    
    @staticmethod
    def create_webapp_login_url(telegram_id: str, webapp_url: str) -> Optional[str]:
        """Veb-ilova uchun login URL yaratish"""
        token = AuthManager.authenticate_user(telegram_id)
        
        if token:
            return f"{webapp_url}/auth/telegram?token={token}"
        
        return None
    
    @staticmethod
    def validate_organization_access(user_id: int, org_id: int) -> bool:
        """Foydalanuvchining tashkilotga kirishini tekshirish"""
        from database import get_db_session, Organization
        
        session = get_db_session()
        try:
            org = session.query(Organization).filter(
                Organization.id == org_id,
                Organization.user_id == user_id
            ).first()
            return org is not None
        finally:
            session.close()

if __name__ == "__main__":
    # Test
    test_data = {"user_id": 123}
    token = create_access_token(test_data)
    print(f"Generated token: {token}")
    
    verified = verify_token(token)
    print(f"Verified token: {verified}")