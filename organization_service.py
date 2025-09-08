#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Tashkilot boshqarish xizmatlari
"""

import re
import requests
from typing import Optional, Dict, Any
from datetime import datetime
from database import get_db_session, Organization, User
from config import MYGOV_API_URL, MYGOV_API_KEY

class OrganizationService:
    """Tashkilot boshqarish xizmatlari"""
    
    @staticmethod
    def validate_inn(inn: str) -> bool:
        """INN formatini tekshirish"""
        # O'zbekiston INN formati: 9 raqam
        if not inn or not inn.isdigit() or len(inn) != 9:
            return False
        
        # Nazorat raqamni tekshirish (soddalashtirilgan)
        weights = [8, 7, 6, 5, 4, 3, 2]
        total = sum(int(inn[i]) * weights[i] for i in range(7))
        check_digit = (total % 11) % 10
        
        return int(inn[8]) == check_digit
    
    @staticmethod
    def validate_account_number(account: str) -> bool:
        """Hisob raqami formatini tekshirish"""
        # O'zbekiston bank hisob raqami: 20 raqam
        return bool(account and account.isdigit() and len(account) == 20)
    
    @staticmethod
    def validate_passport(passport: str) -> bool:
        """Pasport seriya va raqamini tekshirish"""
        # Format: AB1234567 (2 harf + 7 raqam)
        pattern = r'^[A-Z]{2}\d{7}$'
        return bool(re.match(pattern, passport.upper()))
    
    @staticmethod
    async def verify_with_mygov(inn: str, name: str) -> Dict[str, Any]:
        """my.gov.uz orqali ma'lumotlarni tekshirish"""
        # Demo rejim - haqiqiy API integratsiyasi keyinroq qo'shiladi
        if not MYGOV_API_KEY:
            return {
                "success": True,
                "verified": True,
                "data": {
                    "inn": inn,
                    "name": name,
                    "status": "active",
                    "verified_at": datetime.utcnow().isoformat()
                },
                "message": "Demo rejimda tasdiqlandi"
            }
        
        try:
            headers = {
                "Authorization": f"Bearer {MYGOV_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inn": inn,
                "name": name
            }
            
            # API so'rovi (demo maqsadida)
            response = requests.post(
                f"{MYGOV_API_URL}/organization/verify",
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "verified": True,
                    "data": response.json(),
                    "message": "Ma'lumotlar tasdiqlandi"
                }
            else:
                return {
                    "success": False,
                    "verified": False,
                    "error": f"Tasdiqlanmadi: {response.status_code}",
                    "message": "Ma'lumotlarni tekshirib qayta urinib ko'ring"
                }
                
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "verified": False,
                "error": str(e),
                "message": "my.gov.uz bilan bog'lanishda xatolik"
            }
    
    @staticmethod
    def create_organization(user_id: int, data: Dict[str, str]) -> Dict[str, Any]:
        """Yangi tashkilot yaratish"""
        session = get_db_session()
        
        try:
            # INN tekshirish
            if not OrganizationService.validate_inn(data.get("inn", "")):
                return {
                    "success": False,
                    "error": "INN formati noto'g'ri",
                    "message": "INN 9 raqamdan iborat bo'lishi kerak"
                }
            
            # Hisob raqami tekshirish
            if not OrganizationService.validate_account_number(data.get("account", "")):
                return {
                    "success": False,
                    "error": "Hisob raqami formati noto'g'ri",
                    "message": "Hisob raqami 20 raqamdan iborat bo'lishi kerak"
                }
            
            # Pasport tekshirish
            if not OrganizationService.validate_passport(data.get("passport", "")):
                return {
                    "success": False,
                    "error": "Pasport formati noto'g'ri",
                    "message": "Pasport AB1234567 formatida bo'lishi kerak"
                }
            
            # INN takrorlanishini tekshirish
            existing_org = session.query(Organization).filter(
                Organization.inn == data["inn"]
            ).first()
            
            if existing_org:
                return {
                    "success": False,
                    "error": "INN allaqachon ro'yxatdan o'tkazilgan",
                    "message": "Bu INN bilan tashkilot allaqachon mavjud"
                }
            
            # Yangi tashkilot yaratish
            organization = Organization(
                user_id=user_id,
                name=data["name"],
                inn=data["inn"],
                account_number=data["account"],
                director_passport=data["passport"],
                address=data.get("address", ""),
                phone=data.get("phone", ""),
                email=data.get("email", ""),
                status="pending"
            )
            
            session.add(organization)
            session.commit()
            session.refresh(organization)
            
            return {
                "success": True,
                "organization_id": organization.id,
                "message": "Tashkilot muvaffaqiyatli ro'yxatdan o'tkazildi",
                "status": "pending"
            }
            
        except Exception as e:
            session.rollback()
            return {
                "success": False,
                "error": str(e),
                "message": "Tashkilot yaratishda xatolik yuz berdi"
            }
        finally:
            session.close()
    
    @staticmethod
    def get_user_organizations(user_id: int) -> list:
        """Foydalanuvchi tashkilotlarini olish"""
        session = get_db_session()
        
        try:
            organizations = session.query(Organization).filter(
                Organization.user_id == user_id
            ).all()
            
            return [
                {
                    "id": org.id,
                    "name": org.name,
                    "inn": org.inn,
                    "status": org.status,
                    "created_at": org.created_at.strftime("%Y-%m-%d")
                }
                for org in organizations
            ]
        finally:
            session.close()
    
    @staticmethod
    def get_organization_details(org_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """Tashkilot batafsil ma'lumotlari"""
        session = get_db_session()
        
        try:
            org = session.query(Organization).filter(
                Organization.id == org_id,
                Organization.user_id == user_id
            ).first()
            
            if not org:
                return None
            
            return {
                "id": org.id,
                "name": org.name,
                "inn": org.inn,
                "account_number": org.account_number,
                "director_passport": org.director_passport,
                "address": org.address,
                "phone": org.phone,
                "email": org.email,
                "status": org.status,
                "created_at": org.created_at.strftime("%Y-%m-%d %H:%M"),
                "verified_at": org.verified_at.strftime("%Y-%m-%d %H:%M") if org.verified_at else None
            }
        finally:
            session.close()

class RegistrationWorkflow:
    """Ro'yxatdan o'tkazish jarayoni"""
    
    def __init__(self):
        self.steps = [
            "inn",
            "name", 
            "account",
            "passport",
            "address",
            "phone",
            "confirm"
        ]
        self.current_data = {}
    
    def get_step_message(self, step: str) -> str:
        """Qadam uchun xabar"""
        messages = {
            "inn": """
📝 **1-qadam: INN raqami**

Tashkilotning INN raqamini kiriting:
💡 Masalan: 123456789

⚠️ **Eslatma:** INN 9 raqamdan iborat bo'lishi kerak
            """,
            
            "name": """
📝 **2-qadam: Tashkilot nomi**

Tashkilotning to'liq nomini kiriting:
💡 Masalan: "Toshkent Transport" MChJ

⚠️ **Eslatma:** Nomi aniq va to'liq bo'lishi kerak
            """,
            
            "account": """
📝 **3-qadam: Hisob raqami**

Bank hisob raqamini kiriting:
💡 Masalan: 20208000100110000001

⚠️ **Eslatma:** 20 raqamdan iborat bo'lishi kerak
            """,
            
            "passport": """
📝 **4-qadam: Direktor pasporti**

Direktor pasport seriya va raqamini kiriting:
💡 Masalan: AB1234567

⚠️ **Eslatma:** 2 harf + 7 raqam formatida
            """,
            
            "address": """
📝 **5-qadam: Manzil**

Tashkilot manzilini kiriting:
💡 Masalan: Toshkent sh., Chilonzor t., A.Temur ko'ch., 15-uy

⚠️ **Eslatma:** To'liq manzilni kiriting
            """,
            
            "phone": """
📝 **6-qadam: Telefon raqami**

Tashkilot telefon raqamini kiriting:
💡 Masalan: +998 71 123-45-67

⚠️ **Eslatma:** To'liq telefon raqamini kiriting
            """,
            
            "confirm": """
📋 **Ma'lumotlarni tasdiqlash**

Kiritilgan ma'lumotlar:

🏢 **Nomi:** {name}
🆔 **INN:** {inn}
🏦 **Hisob raqami:** {account}
👨‍💼 **Direktor pasporti:** {passport}
📍 **Manzil:** {address}
📞 **Telefon:** {phone}

Ma'lumotlar to'g'rimi?

✅ **"Ha"** - Tasdiqlash
❌ **"Yo'q"** - Qayta boshlash
            """
        }
        
        if step == "confirm":
            return messages[step].format(**self.current_data)
        
        return messages.get(step, "Noma'lum qadam")
    
    def validate_step(self, step: str, value: str) -> Dict[str, Any]:
        """Qadam validatsiyasi"""
        validators = {
            "inn": OrganizationService.validate_inn,
            "account": OrganizationService.validate_account_number,
            "passport": OrganizationService.validate_passport,
            "name": lambda x: bool(x.strip()) and len(x.strip()) >= 3,
            "address": lambda x: bool(x.strip()) and len(x.strip()) >= 10,
            "phone": lambda x: bool(x.strip()) and len(x.strip()) >= 9
        }
        
        validator = validators.get(step)
        if validator and not validator(value):
            return {
                "valid": False,
                "message": f"{step.title()} formati noto'g'ri"
            }
        
        return {"valid": True}

if __name__ == "__main__":
    # Test
    print("OrganizationService test:")
    print(f"INN validation: {OrganizationService.validate_inn('123456789')}")
    print(f"Account validation: {OrganizationService.validate_account_number('20208000100110000001')}")
    print(f"Passport validation: {OrganizationService.validate_passport('AB1234567')}")