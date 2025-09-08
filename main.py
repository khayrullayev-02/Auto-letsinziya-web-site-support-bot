#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Telegram Universal Bot
Uzbek tilidagi avtolitsenziya tizimi uchun Telegram bot
"""

import os
import logging
from typing import Dict, Any
try:
    from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
    from telegram.ext import (
        Application, 
        CommandHandler, 
        MessageHandler, 
        filters, 
        ContextTypes,
        ConversationHandler
    )
except ImportError:
    print("❌ python-telegram-bot kutubxonasini to'g'ri o'rnatish kerak")
    print("📦 Buyruq: pip install python-telegram-bot --upgrade")
    exit(1)
from database import init_db, get_db_session, get_user_by_telegram_id, create_user
from auth import create_access_token, verify_token
from organization_service import OrganizationService, RegistrationWorkflow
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

# User sessions - haqiqiy loyihada Redis ishlatiladi
user_sessions = {}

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
        
        if update.message:
            await update.message.reply_text(
                welcome_message,
                reply_markup=self.main_keyboard,
                parse_mode='Markdown'
            )
        
        # Foydalanuvchini bazaga saqlash
        try:
            existing_user = get_user_by_telegram_id(str(user.id))
            if not existing_user:
                create_user(
                    telegram_id=str(user.id),
                    first_name=user.first_name,
                    last_name=user.last_name or '',
                    username=user.username or ''
                )
                logger.info(f"Yangi foydalanuvchi yaratildi: {user.id} - {user.first_name}")
            else:
                logger.info(f"Mavjud foydalanuvchi: {user.id} - {user.first_name}")
        except Exception as e:
            logger.error(f"Database xatolik: {e}")

    async def handle_organization_registration(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tashkilot ro'yxatdan o'tkazish"""
        user = update.effective_user
        if not user:
            return
            
        # Sessiya boshlash
        user_sessions[user.id] = {
            'workflow': RegistrationWorkflow(),
            'current_step': 0,
            'data': {}
        }
        
        workflow = user_sessions[user.id]['workflow']
        first_step = workflow.steps[0]
        message = workflow.get_step_message(first_step)
        
        if update.message:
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
        
        if update.message:
            await update.message.reply_text(message, parse_mode='Markdown')

    async def handle_personal_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Shaxsiy menyularni ko'rsatish"""
        message = """
👤 **Shaxsiy menyular**

Quyidagi bo'limlardan birini tanlang:
        """
        
        if update.message:
            await update.message.reply_text(
                message, 
                reply_markup=self.personal_keyboard,
                parse_mode='Markdown'
            )

    async def handle_organization_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tashkilot ma'lumotlarini ko'rsatish"""
        user = update.effective_user
        if not user:
            return
            
        try:
            db_user = get_user_by_telegram_id(str(user.id))
            if not db_user:
                if update.message:
                    await update.message.reply_text(
                        "⚠️ Avval ro'yxatdan o'ting!", 
                        reply_markup=self.main_keyboard
                    )
                return
            
            organizations = OrganizationService.get_user_organizations(int(db_user.id))
            
            if not organizations:
                message = """
📊 **Tashkilot ma'lumotlari**

❌ Sizda hali ro'yxatdan o'tkazilgan tashkilot yo'q.

🏢 Tashkilotni ro'yxatdan o'tkazish uchun "Tashkilotni ulash" tugmasini bosing.
                """
            else:
                org_list = "\n\n".join([
                    f"🏢 **{org['name']}**\n"
                    f"🆔 INN: {org['inn']}\n"
                    f"📅 Sana: {org['created_at']}\n"
                    f"✅ Holat: {org['status']}"
                    for org in organizations
                ])
                
                message = f"""
📊 **Sizning tashkilotlaringiz**

{org_list}

Batafsil ma'lumot uchun veb-saytga o'ting:
{WEBAPP_URL}/dashboard
                """
            
            if update.message:
                await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Organization info error: {e}")
            if update.message:
                await update.message.reply_text(
                    "⚠️ Xatolik yuz berdi. Qayta urinib ko'ring.",
                    reply_markup=self.main_keyboard
                )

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
        
        if update.message:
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
        
        if update.message:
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
        
        if update.message:
            await update.message.reply_text(
                message, 
                reply_markup=settings_keyboard,
                parse_mode='Markdown'
            )

    async def handle_back_button(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Orqaga tugmasi"""
        if update.message:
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
        elif text == "📈 Statistikalar":
            await self.handle_statistics(update, context)
        elif text == "🚗 Avtomobillar":
            await self.handle_vehicles(update, context)
        elif text == "📋 Putyovka va litsenziya":
            await self.handle_licenses(update, context)
        elif text == "🔍 Tekshiruvlar":
            await self.handle_inspections(update, context)
        elif text == "💳 To'lovlar":
            await self.handle_payments(update, context)
        elif text == "🆘 Yordam (Support)":
            await self.handle_support(update, context)
        elif text == "📞 Call Center":
            await self.handle_call_center(update, context)
        elif text == "⚙️ Sozlamalar":
            await self.handle_settings(update, context)
        elif text == "🔙 Orqaga":
            await self.handle_back_button(update, context)
        else:
            # Agar foydalanuvchi ro'yxatdan o'tkazish jarayonida bo'lsa
            await self.handle_registration_input(update, context, text)

    async def handle_registration_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Ro'yxatdan o'tkazish jarayonidagi kirishlarni boshqarish"""
        user = update.effective_user
        if not user or user.id not in user_sessions:
            if update.message:
                await update.message.reply_text(
                    "Kechirasiz, bu buyruqni tushunmadim. Iltimos, menyudan tanlang.",
                    reply_markup=self.main_keyboard
                )
            return
        
        session = user_sessions[user.id]
        workflow = session['workflow']
        current_step_index = session['current_step']
        
        if current_step_index >= len(workflow.steps):
            # Sessiyani tozalash
            del user_sessions[user.id]
            if update.message:
                await update.message.reply_text(
                    "Ro'yxatdan o'tkazish tugallandi.",
                    reply_markup=self.main_keyboard
                )
            return
        
        current_step = workflow.steps[current_step_index]
        
        # Tasdiqlash qadami
        if current_step == "confirm":
            if text.lower() in ["ha", "yes", "✅"]:
                # Ma'lumotlarni saqlash
                await self.save_organization(update, session['data'])
                del user_sessions[user.id]
            elif text.lower() in ["yo'q", "no", "❌"]:
                # Qayta boshlash
                user_sessions[user.id] = {
                    'workflow': RegistrationWorkflow(),
                    'current_step': 0,
                    'data': {}
                }
                workflow = user_sessions[user.id]['workflow']
                message = workflow.get_step_message(workflow.steps[0])
                if update.message:
                    await update.message.reply_text(message, parse_mode='Markdown')
            else:
                if update.message:
                    await update.message.reply_text(
                        "⚠️ Iltimos, 'Ha' yoki 'Yo'q' deb javob bering."
                    )
            return
        
        # Ma'lumotni validatsiya qilish
        validation = workflow.validate_step(current_step, text)
        if not validation['valid']:
            if update.message:
                await update.message.reply_text(
                    f"❌ {validation['message']}\n\nIltimos, to'g'ri formatda qayta kiriting."
                )
            return
        
        # Ma'lumotni saqlash
        session['data'][current_step] = text
        session['current_step'] += 1
        
        # Keyingi qadamga o'tish
        next_step_index = session['current_step']
        if next_step_index < len(workflow.steps):
            next_step = workflow.steps[next_step_index]
            message = workflow.get_step_message(next_step)
            if update.message:
                await update.message.reply_text(message, parse_mode='Markdown')
        else:
            # Barcha qadamlar tugallandi
            del user_sessions[user.id]
            if update.message:
                await update.message.reply_text(
                    "✅ Ma'lumotlar to'plandi. Tashkilot ro'yxatdan o'tkazildi!",
                    reply_markup=self.main_keyboard
                )
    
    async def save_organization(self, update: Update, data: Dict[str, str]):
        """Tashkilotni bazaga saqlash"""
        user = update.effective_user
        if not user:
            return
        
        try:
            db_user = get_user_by_telegram_id(str(user.id))
            if not db_user:
                if update.message:
                    await update.message.reply_text(
                        "❌ Foydalanuvchi topilmadi!",
                        reply_markup=self.main_keyboard
                    )
                return
            
            result = OrganizationService.create_organization(int(db_user.id), data)
            
            if result['success']:
                message = f"""
✅ **Tashkilot muvaffaqiyatli ro'yxatdan o'tkazildi!**

📋 **Ma'lumotlar:**
🏢 Nomi: {data['name']}
🆔 INN: {data['inn']}
✅ Holat: Tasdiqlanishni kutmoqda

🔄 Ma'lumotlar my.gov.uz orqali tasdiqlanadi.
📧 Natija haqida xabar olasiz.

🌐 Batafsil ma'lumot: {WEBAPP_URL}/dashboard
                """
            else:
                message = f"❌ **Xatolik:** {result['message']}"
            
            if update.message:
                await update.message.reply_text(
                    message, 
                    parse_mode='Markdown',
                    reply_markup=self.main_keyboard
                )
            
        except Exception as e:
            logger.error(f"Save organization error: {e}")
            if update.message:
                await update.message.reply_text(
                    "❌ Tashkilotni saqlashda xatolik yuz berdi. Qayta urinib ko'ring.",
                    reply_markup=self.main_keyboard
                )
    
    async def handle_statistics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Statistikalar"""
        message = """
📈 **Statistikalar**

📊 **Ushbu oy:**
• Yangi litsenziyalar: 5
• To'lovlar: 2,500,000 so'm
• Tekshiruvlar: 12

📈 **Jami:**
• Litsenziyalar: 45
• Avtomobillar: 23
• Hodimlar: 67

📅 **Oxirgi faollik:** Bugun, 14:30
        """
        if update.message:
            await update.message.reply_text(message, parse_mode='Markdown')
    
    async def handle_vehicles(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Avtomobillar"""
        message = """
🚗 **Avtomobillar**

🚙 **Cobalt** (01A123BC)
• Yili: 2020
• Rangi: Oq
• Holat: Faol
• Litsenziya: Amal qiladi

🚐 **Damas** (10B456DE)
• Yili: 2019
• Rangi: Ko'k
• Holat: Faol
• Litsenziya: Yangilanishi kerak

➕ **Yangi avtomobil qo'shish** uchun veb-saytga o'ting
        """
        if update.message:
            await update.message.reply_text(message, parse_mode='Markdown')
    
    async def handle_licenses(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Putyovka va litsenziyalar"""
        message = """
📋 **Putyovka va litsenziyalar**

📄 **Faol litsenziyalar:**
• Yuk tashish litsenziyasi
  📅 Amal qiladi: 2025-12-31
  💰 To'langan: 1,500,000 so'm

• Yo'lovchi tashish litsenziyasi
  📅 Amal qiladi: 2025-06-15
  💰 To'langan: 800,000 so'm

🔄 **Yangilanishi kerak:**
• Maxsus transport litsenziyasi
  ⚠️ 15 kun qoldi

➕ **Yangi litsenziya olish**
💳 **To'lovlarni ko'rish**
        """
        if update.message:
            await update.message.reply_text(message, parse_mode='Markdown')
    
    async def handle_inspections(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Tekshiruvlar"""
        message = """
🔍 **Tekshiruvlar**

✅ **Tugallangan tekshiruvlar:**
• Texnik ko'rik (01A123BC)
  📅 2024-08-15
  ✅ Muvaffaqiyatli

• Tibbiy ko'rik (Haydovchi: A.Karimov)
  📅 2024-08-20
  ✅ Muvaffaqiyatli

📅 **Rejalashtirilgan:**
• Texnik ko'rik (10B456DE)
  📅 2024-09-25
  🕐 09:00
  📍 Chilonzor PKB

📞 **Bron qilish:** +998 71 123-45-67
        """
        if update.message:
            await update.message.reply_text(message, parse_mode='Markdown')
    
    async def handle_payments(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """To'lovlar"""
        message = """
💳 **To'lovlar**

💰 **So'nggi to'lovlar:**
• Litsenziya yangilash
  💵 500,000 so'm
  📅 2024-08-30
  ✅ To'langan (Payme)

• Texnik ko'rik
  💵 150,000 so'm
  📅 2024-08-15
  ✅ To'langan (Click)

⏳ **To'lanishi kerak:**
• Maxsus transport litsenziyasi
  💵 1,200,000 so'm
  📅 Muddat: 2024-09-30
  💳 To'lash

📊 **Jami to'lovlar (2024):** 5,750,000 so'm
        """
        if update.message:
            await update.message.reply_text(message, parse_mode='Markdown')

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Xatoliklarni ishlov berish"""
        logger.error("Xatolik yuz berdi:", exc_info=context.error)
        if update and update.message:
            if update.message:
                await update.message.reply_text(
                    "⚠️ Texnik xatolik yuz berdi. Iltimos, qayta urinib ko'ring yoki yordam xizmatiga murojaat qiling."
                )

async def main_async():
    """Asenkron bot ishga tushirish"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN o'rnatilmagan!")
        return
    
    # Database ni ishga tushirish
    init_db()
    
    # Bot obyektini yaratish
    bot = AvtoLitsenziyaBot()
    
    try:
        # Application yaratish
        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        
        # Application-ni initialize qilish
        await application.initialize()
        
    except Exception as e:
        logger.error(f"Application yaratishda xatolik: {e}")
        return
    
    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", bot.start_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_text_messages))
    application.add_error_handler(bot.error_handler)
    
    # Botni ishga tushirish
    logger.info("✅ AvtoLitsenziya Pro bot muvaffaqiyatli ishga tushdi!")
    try:
        username = await application.bot.get_me()
        username_str = username.username if username else "noma'lum"
        logger.info(f"🤖 Bot username: @{username_str}")
    except Exception as e:
        logger.info(f"🤖 Bot username: noma'lum ({e})")
    logger.info("📱 /start buyrug'i bilan botni test qiling")
    
    # Botni ishga tushirish
    await application.start()
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    # Bot to'xtatilishini kutish
    try:
        import asyncio
        await asyncio.Future()  # run forever
    except (KeyboardInterrupt, SystemExit):
        logger.info("🛑 Bot to'xtatilmoqda...")
    finally:
        await application.stop()
        await application.shutdown()

def main():
    """Botni ishga tushirish (sync wrapper)"""
    import asyncio
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n🛑 Bot to'xtatildi (Ctrl+C)")
    except Exception as e:
        logger.error(f"Bot xatoligi: {e}")

if __name__ == "__main__":
    main()