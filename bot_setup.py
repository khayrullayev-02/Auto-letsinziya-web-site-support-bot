#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro Bot - Setup va Test + Superadmin
"""

import os
import sys


def check_environment():
    """Environment sozlamalarini tekshirish"""
    print("🔍 Environment sozlamalari tekshirilmoqda...")

    required_env_vars = [
        "DATABASE_URL",
        "PGDATABASE",
        "PGHOST",
        "PGPORT",
        "PGUSER",
        "PGPASSWORD",
        "TELEGRAM_BOT_TOKEN",
        "SUPERADMIN_USERNAME",
        "SUPERADMIN_PASSWORD"
    ]

    missing_vars = []
    for var in required_env_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        print(f"❌ Quyidagi environment o'zgaruvchilar yetishmayapti: {', '.join(missing_vars)}")
        return False

    print("✅ Barcha zaruriy environment o'zgaruvchilar mavjud")
    return True


def check_superadmin():
    """Superadmin login-parolini tekshirish"""
    username = os.getenv("SUPERADMIN_USERNAME")
    password = os.getenv("SUPERADMIN_PASSWORD")

    if not username or not password:
        print("⚠️ Superadmin ma'lumotlari topilmadi (.env faylga qo‘shing)")
        return False

    print(f"✅ Superadmin sozlandi (username: {username})")
    return True


def check_telegram_token():
    """Telegram bot tokenini tekshirish"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        print("⚠️  TELEGRAM_BOT_TOKEN o'rnatilmagan")
        print("📝 Botni test qilish uchun quyidagi qadamlarni bajaring:")
        print("   1. @BotFather ga murojaat qiling")
        print("   2. /newbot buyrug'i bilan yangi bot yarating")
        print("   3. Olingan tokenni TELEGRAM_BOT_TOKEN sifatida saqlang")
        return False

    print("✅ Telegram bot token topildi")
    return True


def setup_database():
    """Database ni sozlash"""
    print("🗄️  Database sozlanmoqda...")

    try:
        from database import init_db
        init_db()
        print("✅ Database muvaffaqiyatli sozlandi")
        return True
    except Exception as e:
        print(f"❌ Database sozlashda xatolik: {e}")
        return False


def test_database_connection():
    """Database ulanishini test qilish"""
    print("🔌 Database ulanishi test qilinmoqda...")

    try:
        from database import get_db_session, User
        session = get_db_session()

        # Test query
        user_count = session.query(User).count()
        session.close()

        print(f"✅ Database ulanishi muvaffaqiyatli (Foydalanuvchilar soni: {user_count})")
        return True
    except Exception as e:
        print(f"❌ Database ulanish xatoligi: {e}")
        return False


def create_demo_data():
    """Demo ma'lumotlarni yaratish"""
    print("📊 Demo ma'lumotlar yaratilmoqda...")

    try:
        from database import get_db_session, User
        session = get_db_session()

        demo_user = session.query(User).filter(User.telegram_id == "demo_user").first()
        if not demo_user:
            demo_user = User(
                telegram_id="demo_user",
                first_name="Demo",
                last_name="User",
                username="demo_user",
                language="uz"
            )
            session.add(demo_user)
            session.commit()
            print("✅ Demo foydalanuvchi yaratildi")
        else:
            print("ℹ️  Demo foydalanuvchi allaqachon mavjud")

        session.close()
        return True
    except Exception as e:
        print(f"❌ Demo ma'lumotlar yaratishda xatolik: {e}")
        return False


def main():
    """Asosiy setup jarayoni"""
    print("🚀 AvtoLitsenziya Pro Bot - Setup boshlandi")
    print("=" * 50)

    # Environment tekshirish
    if not check_environment():
        print("❌ Setup bajarilmadi: Environment xatoliklari")
        return False

    # Superadmin tekshirish
    check_superadmin()

    # Telegram token tekshirish
    token_available = check_telegram_token()

    # Database sozlash
    if not setup_database():
        print("❌ Setup bajarilmadi: Database xatoliklari")
        return False

    # Database ulanishini test qilish
    if not test_database_connection():
        print("❌ Setup bajarilmadi: Database ulanish xatoliklari")
        return False

    # Demo ma'lumotlar yaratish
    create_demo_data()

    print("=" * 50)

    if token_available:
        print("✅ Setup muvaffaqiyatli yakunlandi!")
        print("🤖 Botni ishga tushirish uchun: python main.py")
    else:
        print("⚠️  Setup deyarli tugallandi!")
        print("🔑 Botni ishlatish uchun TELEGRAM_BOT_TOKEN ni sozlang")
        print("🤖 Keyin botni ishga tushiring: python main.py")

    print("\n📋 Qo'shimcha ma'lumot:")
    print("   - Database: PostgreSQL")
    print("   - Bot tili: O'zbek tili")
    print("   - Xavfsizlik: JWT tokenlar")
    print("   - API: my.gov.uz integratsiyasi")

    return True


if __name__ == "__main__":
    main()
