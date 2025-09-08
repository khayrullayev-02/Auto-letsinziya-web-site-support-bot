from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

# Superadmin login va parol (config.py ga o‘tkazib qo‘ysang ham bo‘ladi)
SUPERADMIN_LOGIN = "admin"
SUPERADMIN_PASSWORD = "1234"

# State’lar
WAITING_FOR_LOGIN, WAITING_FOR_PASSWORD, WAITING_FOR_ACTION = range(3)

# /superadmin buyrug‘i
async def superadmin_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔑 Superadmin loginini kiriting:")
    return WAITING_FOR_LOGIN

# Login tekshirish
async def check_login(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == SUPERADMIN_LOGIN:
        await update.message.reply_text("✅ Login to‘g‘ri!\nEndi parolni kiriting:")
        return WAITING_FOR_PASSWORD
    else:
        await update.message.reply_text("❌ Noto‘g‘ri login! Qaytadan /superadmin buyrug‘ini bosing.")
        return ConversationHandler.END

# Parol tekshirish
async def check_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == SUPERADMIN_PASSWORD:
        await update.message.reply_text(
            "✅ Xush kelibsiz, Superadmin!\n\nTashkilotlarni tekshirish uchun /check_orgs buyrug‘ini bosing."
        )
        return ConversationHandler.END
    else:
        await update.message.reply_text("❌ Noto‘g‘ri parol! Qaytadan /superadmin buyrug‘ini bosing.")
        return ConversationHandler.END

# Tashkilotni ko‘rsatish (dummy misol — database qo‘shilsa real ma’lumot chiqadi)
async def check_orgs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    org_name = "Test Tashkilot"
    org_info = f"📋 Yangi tashkilot:\n\n🏢 Nomi: {org_name}\n📞 Telefon: +998901234567"

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Tasdiqlash", callback_data="approve_org"),
         InlineKeyboardButton("❌ Rad etish", callback_data="reject_org")]
    ])

    await update.message.reply_text(org_info, reply_markup=keyboard)
    return WAITING_FOR_ACTION

# Tugmalarni qayta ishlash
async def process_org_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "approve_org":
        await query.edit_message_text("✅ Tashkilot tasdiqlandi!")
    elif query.data == "reject_org":
        await query.edit_message_text("❌ Tashkilot rad etildi!")

    return ConversationHandler.END

# Cancel
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Amal bekor qilindi.")
    return ConversationHandler.END

# Handlerlarni ro‘yxatdan o‘tkazish
def register_superadmin_handlers(application):
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("superadmin", superadmin_start)],
        states={
            WAITING_FOR_LOGIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_login)],
            WAITING_FOR_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_password)],
            WAITING_FOR_ACTION: [CallbackQueryHandler(process_org_action)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("check_orgs", check_orgs))
