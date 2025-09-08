#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro Bot - Ishga tushirish skripti
"""

import os
import sys
import logging

def setup_logging():
    """Logging sozlash"""
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('bot.log', encoding='utf-8')
        ]
    )

def check_bot_token():
    """Bot tokenini tekshirish"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN o'rnatilmagan!")
        print("\n📝 Quyidagi qadamlarni bajaring:")
        print("1. @BotFather ga murojaat qiling")
        print("2. /newbot buyrug'i bilan yangi bot yarating")
        print("3. Olingan tokenni TELEGRAM_BOT_TOKEN environment variable sifatida saqlang")
        print("\nReplit da:")
        print("- Secrets tab ni oching")
        print("- TELEGRAM_BOT_TOKEN key qo'shing")
        print("- Bot tokenini value sifatida kiriting")
        return False
    
    # Token formatini tekshirish
    if not token.count(':') == 1 or len(token) < 35:
        print("❌ TELEGRAM_BOT_TOKEN formati noto'g'ri!")
        print("Token quyidagicha ko'rinishi kerak: 123456789:ABCdefGHI...")
        return False
    
    print("✅ Telegram bot token to'g'ri formatda")
    return True

def check_database():
    """Database mavjudligini tekshirish"""
    db_url = os.getenv("DATABASE_URL")
    
    if not db_url:
        print("❌ DATABASE_URL topilmadi!")
        return False
    
    print("✅ Database ulanish ma'lumotlari mavjud")
    return True

def start_bot():
    """Botni ishga tushirish"""
    print("🚀 AvtoLitsenziya Pro Bot ishga tushmoqda...")
    print("=" * 50)
    
    # Tokenni tekshirish
    if not check_bot_token():
        return False
    
    # Database ni tekshirish
    if not check_database():
        return False
    
    # Setup ni bajarish
    print("⚙️  Dastlabki sozlamalar...")
    try:
        from bot_setup import setup_database, test_database_connection
        
        if not setup_database():
            print("❌ Database sozlash xatoligi")
            return False
        
        if not test_database_connection():
            print("❌ Database ulanish xatoligi")
            return False
            
    except Exception as e:
        print(f"❌ Setup xatoligi: {e}")
        return False
    
    # Botni ishga tushirish
    print("🤖 Bot ishga tushirilmoqda...")
    try:
        from main import main
        main()
    except KeyboardInterrupt:
        print("\n🛑 Bot to'xtatildi (Ctrl+C)")
        return True
    except Exception as e:
        print(f"❌ Bot ishga tushishda xatolik: {e}")
        return False
    
    return True

if __name__ == "__main__":
    setup_logging()
    
    print("🇺🇿 AvtoLitsenziya Pro - Telegram Universal Bot")
    print("Tashkilotlar uchun avtolitsenziya boshqaruvi")
    print("")
    
    success = start_bot()
    
    if not success:
        print("\n❌ Bot ishga tushmadi. Xatoliklarni tuzating va qayta urinib ko'ring.")
        sys.exit(1)
    else:
        print("\n✅ Bot muvaffaqiyatli ishga tushdi!")
        sys.exit(0)