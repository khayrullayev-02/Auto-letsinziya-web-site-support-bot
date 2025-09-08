#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Telegram Universal Bot
Uzbek tilidagi avtolitsenziya tizimi uchun Telegram bot
"""

import os
import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    ApplicationBuilder, 
    CommandHandler, 
    MessageHandler, 
    filters, 
    ContextTypes,
    ConversationHandler
)
from database import init_db, get_db_session
from auth import create_access_token, verify_token
from config import (
    TELEGRAM_BOT_TOKEN, 
    WEBAPP_URL,
    DATABASE_URL
)

# Logging sozlash
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation states
ORGANIZATION_REGISTRATION = 1
LOGIN_PROCESS = 2
PERSONAL_MENU = 3
SUPPORT_CHAT = 4
SETTINGS_MENU = 5

class AvtoLitsenziyaBot:
    def __init__(self):
        self.main_keyboard = self.create_main_keyboard()
        self.personal_keyboard = self.create_personal_keyboard()
        
    def create_main_keyboard(self):
        """Asosiy menyu klaviaturasi"""
        keyboard = [
            [KeyboardButton("🏢 Tashkilotni ulash")],
            [KeyboardButton("🔐 Kirish (Login)")],
            [KeyboardButton("👤 Shaxsiy menyular")],
            [KeyboardButton("🆘 Yordam (Support)"), KeyboardButton("📞 Call Center")],
            [KeyboardButton("⚙️ Sozlamalar")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    def create_personal_keyboard(self):
        """Shaxsiy menyu klaviaturasi"""
        keyboard = [
            [KeyboardButton("📊 Tashkilot ma'lumotlari")],
            [KeyboardButton("📈 Statistikalar")],
            [KeyboardButton("🚗 Avtomobillar")],
            [KeyboardButton("📋 Putyovka va litsenziya")],
            [KeyboardButton("🔍 Tekshiruvlar")],
            [KeyboardButton("💳 To'lovlar")],
            [KeyboardButton("🔙 Orqaga")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start buyrug'ini ishlov berish"""
        user = update.effective_user
        if not user:
            return
            
        welcome_message = f"""
Assalomu alaykum, {user.first_name}! 👋

**AvtoLitsenziya Pro** botiga xush kelibsiz!

Bu bot orqali siz:
🏢 Tashkilotingizni tizimga ulashingiz
🔐 Xavfsiz kirish va autentifikatsiya
📊 Shaxsiy ma'lumotlaringizni ko'rishingiz
🚗 Avtomobil litsenziyalarini boshqarishingiz
📞 24/7 yordam xizmatidan foydalanishingiz mumkin

Quyidagi tugmalardan birini tanlang:
        """
        
        await update.message.reply_text(
            welcome_message,
            reply_markup=self.main_keyboard,
            parse_mode='Markdown'
        )
        
        # Foydalanuvchini bazaga saqlash
        try:
            session = get_db_session()
            # Database logic will be implemented later
            logger.info(f"Yangi foydalanuvchi: {user.id} - {user.first_name}")
            session.close()
        except Exception as e:
            logger.error(f"Database xatolik: {e}")

    async def handle_organization_registration(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tashkilot ro'yxatdan o'tkazish"""
        message = """
🏢 **Tashkilotni ro'yxatdan o'tkazish**

Iltimos, quyidagi ma'lumotlarni ketma-ket yuboring:

1️⃣ **INN** (Soliq to'lovchining identifikatsiya raqami)
2️⃣ **Hisob raqami**
3️⃣ **Direktor pasporti** ma'lumotlari
4️⃣ **Tashkilot nomi**

Boshlash uchun INN raqamini yuboring:
        """
        
        await update.message.reply_text(message, parse_mode='Markdown')
        return ORGANIZATION_REGISTRATION

    async def handle_login_process(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Kirish jarayonini boshqarish"""
        user = update.effective_user
        if not user:
            return
            
        # JWT token yaratish
        token = create_access_token(data={"user_id": user.id})
        login_url = f"{WEBAPP_URL}/login?token={token}"
        
        message = f"""
🔐 **Tizimga kirish**

Quyidagi havolani bosing va avtomatik tizimga kiring:
{login_url}

⚠️ **Eslatma:** 
- Havola faqat bir marta ishlatiladi
- Havola 15 daqiqa davomida amal qiladi
- Xavfsizlik uchun hech kimga bermang

Yoki login/parol orqali kirish uchun veb-saytga o'ting:
{WEBAPP_URL}
        """
        
        await update.message.reply_text(message, parse_mode='Markdown')

    async def handle_personal_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Shaxsiy menyularni ko'rsatish"""
        message = """
👤 **Shaxsiy menyular**

Quyidagi bo'limlardan birini tanlang:
        """
        
        await update.message.reply_text(
            message, 
            reply_markup=self.personal_keyboard,
            parse_mode='Markdown'
        )

    async def handle_organization_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tashkilot ma'lumotlarini ko'rsatish"""
        # Bu yerda database dan ma'lumotlar olinadi
        message = """
📊 **Tashkilot ma'lumotlari**

🏢 **Nomi:** Test Tashkiloti
🆔 **INN:** 123456789
🏦 **Hisob raqami:** 20208000100110000001
👨‍💼 **Direktor:** Alisher Karimov
📅 **Ro'yxatga olingan:** 2024-01-15

📋 **Hodimlar soni:** 25 kishi
🚗 **Avtomobillar:** 12 ta
✅ **Holat:** Faol

Batafsil ma'lumot uchun veb-saytga o'ting:
{WEBAPP_URL}/dashboard
        """
        
        await update.message.reply_text(message, parse_mode='Markdown')

    async def handle_support(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Yordam xizmati"""
        message = """
🆘 **Yordam xizmati**

Bizning yordam jamoasi 24/7 xizmat ko'rsatadi!

📝 **Savolingizni yozing** - javobni tezda olasiz
📞 **Telefon:** +998 71 123-45-67
💬 **Telegram:** @avtolitsenziya_support
📧 **Email:** support@avtolitsenziya.uz

⏰ **Ish vaqti:** 24/7 (har kuni)
🕐 **Javob vaqti:** 5-15 daqiqa

Savolingizni yozing:
        """
        
        await update.message.reply_text(message, parse_mode='Markdown')
        return SUPPORT_CHAT

    async def handle_call_center(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Call center ma'lumotlari"""
        message = """
📞 **Call Center**

**Issiq liniya:** +998 71 200-30-40

🕘 **Ish vaqti:**
Dushanba-Juma: 09:00 - 18:00
Shanba: 09:00 - 15:00
Yakshanba: Dam olish kuni

📋 **Xizmatlar:**
✅ Konsultatsiya
✅ Texnik yordam  
✅ Tashkilot ro'yxatdan o'tkazish yordami
✅ To'lov masalalari
✅ Litsenziya masalalari

📱 **Telegram orqali aloqa:**
@avtolitsenziya_callcenter
        """
        
        await update.message.reply_text(message, parse_mode='Markdown')

    async def handle_settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Sozlamalar menyusi"""
        keyboard = [
            [KeyboardButton("🇺🇿 Til: O'zbek"), KeyboardButton("🇷🇺 Русский")],
            [KeyboardButton("🔔 Bildirishnomalar")],
            [KeyboardButton("🔙 Orqaga")]
        ]
        settings_keyboard = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        
        message = """
⚙️ **Sozlamalar**

Quyidagi sozlamalarni o'zgartirishingiz mumkin:
        """
        
        await update.message.reply_text(
            message, 
            reply_markup=settings_keyboard,
            parse_mode='Markdown'
        )

    async def handle_back_button(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Orqaga tugmasi"""
        await update.message.reply_text(
            "Asosiy menyuga qaytdingiz:",
            reply_markup=self.main_keyboard
        )

    async def handle_text_messages(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Barcha text xabarlarni ishlov berish"""
        if not update.message or not update.message.text:
            return
            
        text = update.message.text
        
        if text == "🏢 Tashkilotni ulash":
            await self.handle_organization_registration(update, context)
        elif text == "🔐 Kirish (Login)":
            await self.handle_login_process(update, context)
        elif text == "👤 Shaxsiy menyular":
            await self.handle_personal_menu(update, context)
        elif text == "📊 Tashkilot ma'lumotlari":
            await self.handle_organization_info(update, context)
        elif text == "🆘 Yordam (Support)":
            await self.handle_support(update, context)
        elif text == "📞 Call Center":
            await self.handle_call_center(update, context)
        elif text == "⚙️ Sozlamalar":
            await self.handle_settings(update, context)
        elif text == "🔙 Orqaga":
            await self.handle_back_button(update, context)
        else:
            await update.message.reply_text(
                "Kechirasiz, bu buyruqni tushunmadim. Iltimos, menyudan tanlang.",
                reply_markup=self.main_keyboard
            )

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Xatoliklarni ishlov berish"""
        logger.error("Xatolik yuz berdi:", exc_info=context.error)
        if update and update.message:
            await update.message.reply_text(
                "⚠️ Texnik xatolik yuz berdi. Iltimos, qayta urinib ko'ring yoki yordam xizmatiga murojaat qiling."
            )

def main():
    """Botni ishga tushirish"""
    # Database ni ishga tushirish
    init_db()
    
    # Bot obyektini yaratish
    bot = AvtoLitsenziyaBot()
    
    # Application yaratish
    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", bot.start_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_text_messages))
    application.add_error_handler(bot.error_handler)
    
    # Botni ishga tushirish
    logger.info("AvtoLitsenziya Pro bot ishga tushmoqda...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()