#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AvtoLitsenziya Pro - Superadmin va tasdiqlash handlerlari
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes, CallbackQueryHandler, MessageHandler, filters
from datetime import datetime
import secrets

from config import SUPERADMIN_USER_IDS, WEBAPP_URL
from database import get_db_session, Organization, User
from auth import create_api_key, AuthManager

# Simple in-memory map to hold pending rejection reasons: admin_id -> org_id
_PENDING_REJECTS = {}

def is_superadmin(telegram_user_id: int) -> bool:
    try:
        return int(telegram_user_id) in (SUPERADMIN_USER_IDS or [])
    except Exception:
        return False

async def notify_superadmins_about_org(organization_id: int):
    """
    When a new organization is created, call this helper to notify all superadmins
    with Approve / Reject buttons.
    """
    from main import application  # lazy import to avoid circular import

    session = get_db_session()
    try:
        org = session.query(Organization).filter(Organization.id == organization_id).first()
        if not org:
            return
        owner = session.query(User).filter(User.id == org.user_id).first()
        text = f"📢 Yangi tashkilot arizasi\n\nID: {org.id}\nNom: {org.name}\nINN: {org.inn}\nTelefon: {org.phone or '—'}\nEmail: {org.email or '—'}\nAloqador: {owner.first_name} ({owner.telegram_id})"
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"sa_approve:{org.id}"),
                InlineKeyboardButton("❌ Rad etish", callback_data=f"sa_reject:{org.id}")
            ]
        ])
        bots = application.bot
        for admin_id in (SUPERADMIN_USER_IDS or []):
            try:
                await bots.send_message(chat_id=int(admin_id), text=text, reply_markup=keyboard)
            except Exception:
                # ignore failures to message specific superadmin
                pass
    finally:
        session.close()

async def superadmin_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """CallbackQuery handler for approve/reject buttons"""
    query = update.callback_query
    if not query:
        return
    await query.answer()
    data = query.data or ""
    user = query.from_user
    if not is_superadmin(user.id):
        await query.edit_message_text("❌ Sizda bu amalni bajarish huquqi yo'q.")
        return

    if data.startswith("sa_approve:"):
        org_id = int(data.split(":",1)[1])
        await _handle_approve(org_id, user.id, query, context)
    elif data.startswith("sa_reject:"):
        org_id = int(data.split(":",1)[1])
        # ask admin to type rejection reason (we store pending state)
        _PENDING_REJECTS[user.id] = org_id
        await query.edit_message_text("🔻 Rad etish sababi yozing (jo'natgach, tashkilot egasiga xabar boradi).")
        # further text message from this admin will be treated as reason

async def _handle_approve(org_id: int, admin_id: int, query, context: ContextTypes.DEFAULT_TYPE):
    """Mark organization active, create credentials and notify owner"""
    session = get_db_session()
    try:
        org = session.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            await query.edit_message_text("❌ Tashkilot topilmadi.")
            return
        if org.status == "active":
            await query.edit_message_text("⚠️ Bu tashkilot allaqachon tasdiqlangan.")
            return
        # mark active
        org.status = "active"
        org.verified_at = datetime.utcnow()
        session.add(org)
        session.commit()

        # create an API key (long-lived) for org owner
        api_key = create_api_key(user_id=org.user_id, organization_id=org.id)
        # also generate a webapp login URL if available
        try:
            owner = session.query(User).filter(User.id == org.user_id).first()
            web_url = None
            if owner and owner.telegram_id:
                web_url = AuthManager.create_webapp_login_url(str(owner.telegram_id), WEBAPP_URL)
            # notify owner
            owner_msg = f"✅ Hurmatli {owner.first_name},\n\nSizning tashkilotingiz \"{org.name}\" tasdiqlandi.\n\nSizga berilgan API kalit (1 yil):\n`{api_key}`\n\n"
            if web_url:
                owner_msg += f"Veb-ilovaga kirish uchun havola: {web_url}\n\n"
            owner_msg += "Iltimos, kalitni xavfsiz joyda saqlang."
            await context.bot.send_message(chat_id=int(owner.telegram_id), text=owner_msg, parse_mode='Markdown')
        except Exception:
            pass

        await query.edit_message_text(f"✅ Tashkilot (ID: {org.id}) tasdiqlandi va egasiga xabar yuborildi.")
    finally:
        session.close()

async def superadmin_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Catch text messages from superadmins used to provide rejection reason.
    If admin has a pending reject for an org, this message is treated as the reason.
    """
    user = update.effective_user
    if not user:
        return
    if not is_superadmin(user.id):
        return  # ignore non-superadmin texts here

    if user.id not in _PENDING_REJECTS:
        # not in reject flow; ignore
        return

    org_id = _PENDING_REJECTS.pop(user.id)
    reason = update.message.text.strip()
    session = get_db_session()
    try:
        org = session.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            await update.message.reply_text("❌ Tashkilot topilmadi yoki allaqachon o'chirilgan.")
            return
        org.status = "rejected"
        session.add(org)
        session.commit()

        # notify owner with reason
        try:
            owner = session.query(User).filter(User.id == org.user_id).first()
            if owner and owner.telegram_id:
                msg = f"❌ Assalomu alaykum {owner.first_name}.\n\nSiz yuborgan tashkilot \"{org.name}\" rad etildi.\nSabab: {reason}\n\nIltimos, kerakli tuzatishlarni kiritib qayta yuboring."
                await context.bot.send_message(chat_id=int(owner.telegram_id), text=msg)
        except Exception:
            pass

        await update.message.reply_text(f"✅ Tashkilot (ID: {org.id}) rad etildi va egasiga izohi yuborildi.")
    finally:
        session.close()

# helper to create and return handlers to be registered by main.py
def get_handlers():
    return [
        CallbackQueryHandler(superadmin_callback_handler, pattern=r"^sa_(approve|reject):"),
        MessageHandler(filters.TEXT & ~filters.COMMAND, superadmin_text_handler)
    ]
