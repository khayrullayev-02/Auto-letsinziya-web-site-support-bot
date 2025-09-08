#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro Bot - Test skripti
Botning asosiy funksiyalarini test qilish
"""

import os
import sys
import asyncio
from database import init_db, get_db_session, User, Organization
from auth import create_access_token, verify_token
from organization_service import OrganizationService, RegistrationWorkflow
from config import validate_config, DATABASE_URL, JWT_SECRET_KEY

def test_database():
    """Database ulanishini test qilish"""
    print("🗄️  Database test qilinmoqda...")
    
    try:
        init_db()
        session = get_db_session()
        
        # Test query
        user_count = session.query(User).count()
        org_count = session.query(Organization).count()
        
        session.close()
        
        print(f"✅ Database test muvaffaqiyatli")
        print(f"   - Foydalanuvchilar: {user_count}")
        print(f"   - Tashkilotlar: {org_count}")
        return True
        
    except Exception as e:
        print(f"❌ Database test xatoligi: {e}")
        return False

def test_auth():
    """Autentifikatsiya tizimini test qilish"""
    print("🔐 Auth tizimi test qilinmoqda...")
    
    try:
        # Token yaratish va tekshirish
        test_data = {"user_id": 12345, "test": True}
        token = create_access_token(test_data)
        
        # Token tekshirish
        verified_data = verify_token(token)
        
        if verified_data and verified_data["user_id"] == 12345:
            print("✅ Auth test muvaffaqiyatli")
            return True
        else:
            print("❌ Auth test xatoligi: Ma'lumotlar mos kelmadi")
            return False
            
    except Exception as e:
        print(f"❌ Auth test xatoligi: {e}")
        return False

def test_organization_service():
    """Tashkilot xizmatlarini test qilish"""
    print("🏢 Tashkilot xizmatlari test qilinmoqda...")
    
    try:
        # Validatsiya testlari
        inn_valid = OrganizationService.validate_inn("123456789")
        account_valid = OrganizationService.validate_account_number("20208000100110000001")
        passport_valid = OrganizationService.validate_passport("AB1234567")
        
        print(f"   - INN validatsiya: {'✅' if inn_valid else '❌'}")
        print(f"   - Hisob raqami validatsiya: {'✅' if account_valid else '❌'}")
        print(f"   - Pasport validatsiya: {'✅' if passport_valid else '❌'}")
        
        if inn_valid and account_valid and passport_valid:
            print("✅ Tashkilot xizmatlar test muvaffaqiyatli")
            return True
        else:
            print("❌ Tashkilot xizmatlar test xatoligi")
            return False
            
    except Exception as e:
        print(f"❌ Tashkilot xizmatlar test xatoligi: {e}")
        return False

def test_workflow():
    """Ro'yxatdan o'tkazish jarayonini test qilish"""
    print("📝 Workflow test qilinmoqda...")
    
    try:
        workflow = RegistrationWorkflow()
        
        # Qadamlar mavjudligini tekshirish
        expected_steps = ["inn", "name", "account", "passport", "address", "phone", "confirm"]
        if workflow.steps == expected_steps:
            print("✅ Workflow test muvaffaqiyatli")
            return True
        else:
            print("❌ Workflow test xatoligi: Qadamlar mos kelmadi")
            return False
            
    except Exception as e:
        print(f"❌ Workflow test xatoligi: {e}")
        return False

def main():
    """Asosiy test jarayoni"""
    print("🚀 AvtoLitsenziya Pro Bot - Test boshlandi")
    print("=" * 50)
    
    # Environment tekshirish
    try:
        validate_config()
        print("✅ Konfiguratsiya test muvaffaqiyatli")
    except ValueError as e:
        print(f"⚠️  Konfiguratsiya ogohlantirishlari: {e}")
    
    # Testlarni bajarish
    tests = [
        ("Database", test_database),
        ("Authentication", test_auth),
        ("Organization Service", test_organization_service),
        ("Workflow", test_workflow)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed_tests += 1
        except Exception as e:
            print(f"❌ {test_name} test kritik xatoligi: {e}")
    
    print("=" * 50)
    print(f"📊 Test natijalari: {passed_tests}/{total_tests} test muvaffaqiyatli")
    
    if passed_tests == total_tests:
        print("🎉 Barcha testlar muvaffaqiyat bilan o'tdi!")
        print("\n🤖 Bot ishga tushirish uchun:")
        print("   python start_bot.py")
    else:
        print("⚠️  Ba'zi testlar muvaffaqiyatsiz tugadi")
        print("🔧 Xatoliklarni tuzatib qayta urinib ko'ring")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)