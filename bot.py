import os
import sqlite3
import logging
from pathlib import Path
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    ContextTypes, filters
)

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO
)
log = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "8635459856"))
DB_PATH = Path(__file__).with_name("bot_data.sqlite3")

TEXT = {
    "uz": {
        "choose": "Tilni tanlang:",
        "welcome": "Assalomu alaykum! To‘lov ma’lumotlarini ko‘rish uchun tugmani bosing.",
        "pay": "To‘lov ma’lumotlari",
        "receipt": "To‘lovni amalga oshirgach, chek rasmini yoki faylini shu yerga yuboring.",
        "no_card": "Hozircha karta ma’lumotlari kiritilmagan. Iltimos, administratorga murojaat qiling.",
        "card": "Karta raqami: {card}\nKarta egasi: {holder}\n\nTo‘lovdan so‘ng chekni shu botga yuboring.",
        "received": "Chekingiz administratorga yuborildi. Tekshiruv natijasini kuting.",
        "approved": "To‘lov chekingiz administrator tomonidan tasdiqlandi.",
        "rejected": "To‘lov chekingiz administrator tomonidan rad etildi. Batafsil ma’lumot uchun administratorga murojaat qiling.",
        "admin_only": "Bu buyruq faqat administrator uchun.",
        "admin_panel": "Administrator paneli",
        "set_card": "Karta raqamini o‘zgartirish",
        "set_holder": "Karta egasini o‘zgartirish",
        "show": "Joriy ma’lumotlar",
        "ask_card": "Yangi karta raqamini yuboring:",
        "ask_holder": "Karta egasining to‘liq ismini yuboring:",
        "saved": "Saqlandi.",
        "current": "Karta: {card}\nEgasi: {holder}",
        "need_receipt": "Iltimos, chek rasmini yoki PDF/faylini yuboring.",
        "admin_caption": "Yangi to‘lov cheki\nFoydalanuvchi: {name}\nUsername: @{username}\nID: {uid}\n\nChekni bank ilovasi yoki hisob ko‘chirmasi orqali tekshiring. Rasmning o‘zi to‘lov tasdig‘i emas.",
        "approved_admin": "Tasdiqlandi.",
        "rejected_admin": "Rad etildi.",
        "already": "Bu chek bo‘yicha qaror allaqachon qabul qilingan."
    },
    "ru": {
        "choose": "Выберите язык:",
        "welcome": "Здравствуйте! Нажмите кнопку, чтобы увидеть реквизиты для оплаты.",
        "pay": "Реквизиты для оплаты",
        "receipt": "После оплаты отправьте сюда фото или файл чека.",
        "no_card": "Реквизиты пока не добавлены. Обратитесь к администратору.",
        "card": "Номер карты: {card}\nВладелец карты: {holder}\n\nПосле оплаты отправьте чек в этот бот.",
        "received": "Чек отправлен администратору. Дождитесь результата проверки.",
        "approved": "Ваш чек подтверждён администратором.",
        "rejected": "Ваш чек отклонён администратором. Обратитесь к администратору за подробностями.",
        "admin_only": "Эта команда доступна только администратору.",
        "admin_panel": "Панель администратора",
        "set_card": "Изменить номер карты",
        "set_holder": "Изменить владельца карты",
        "show": "Текущие реквизиты",
        "ask_card": "Отправьте новый номер карты:",
        "ask_holder": "Отправьте полное имя владельца карты:",
        "saved": "Сохранено.",
        "current": "Карта: {card}\nВладелец: {holder}",
        "need_receipt": "Отправьте фото чека или PDF/файл.",
        "admin_caption": "Новый чек оплаты\nПользователь: {name}\nUsername: @{username}\nID: {uid}\n\nПроверьте поступление по банковскому приложению или выписке. Само изображение не подтверждает оплату.",
        "approved_admin": "Подтверждено.",
        "rejected_admin": "Отклонено.",
        "already": "По этому чеку решение уже принято."
    },
    "en": {
        "choose": "Choose a language:",
        "welcome": "Hello! Tap the button to view payment details.",
        "pay": "Payment details",
        "receipt": "After paying, send a photo or file of your receipt here.",
        "no_card": "Payment details have not been added yet. Please contact the administrator.",
        "card": "Card number: {card}\nCardholder: {holder}\n\nAfter payment, send the receipt to this bot.",
        "received": "Your receipt was sent to the administrator. Please wait for review.",
        "approved": "Your payment receipt was approved by the administrator.",
        "rejected": "Your payment receipt was rejected by the administrator. Contact the administrator for details.",
        "admin_only": "This command is for the administrator only.",
        "admin_panel": "Administrator panel",
        "set_card": "Change card number",
        "set_holder": "Change cardholder name",
        "show": "Current details",
        "ask_card": "Send the new card number:",
        "ask_holder": "Send the cardholder's full name:",
        "saved": "Saved.",
        "current": "Card: {card}\nCardholder: {holder}",
        "need_receipt": "Please send a receipt photo or PDF/file.",
        "admin_caption": "New payment receipt\nUser: {name}\nUsername: @{username}\nID: {uid}\n\nVerify the payment in the bank app or account statement. An image alone is not proof of payment.",
        "approved_admin": "Approved.",
        "rejected_admin": "Rejected.",
        "already": "A decision has already been made for this receipt."
    }
}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS settings
                    (key TEXT PRIMARY KEY, value TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS users
                    (user_id INTEGER PRIMARY KEY, lang TEXT NOT NULL DEFAULT 'uz')""")
    conn.execute("""CREATE TABLE IF NOT EXISTS receipts
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                     status TEXT NOT NULL DEFAULT 'pending')""")
    conn.commit()
    return conn

def setting(key):
    with db() as c:
        row = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row[0] if row else ""

def set_setting(key, value):
    with db() as c:
        c.execute("INSERT INTO settings(key,value) VALUES(?,?) "
                  "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))

def get_lang(uid):
    with db() as c:
        row = c.execute("SELECT lang FROM users WHERE user_id=?", (uid,)).fetchone()
    return row[0] if row else "uz"

def set_lang(uid, lang):
    with db() as c:
        c.execute("INSERT INTO users(user_id,lang) VALUES(?,?) "
                  "ON CONFLICT(user_id) DO UPDATE SET lang=excluded.lang", (uid, lang))

def tr(uid, key):
    return TEXT.get(get_lang(uid), TEXT["uz"])[key]

def is_admin(uid):
    return uid == ADMIN_ID

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [[InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz"),
           InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
           InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")]]
    await update.message.reply_text("Tilni / язык / language:", reply_markup=InlineKeyboardMarkup(kb))

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    lang = q.data.split("_", 1)[1]
    set_lang(q.from_user.id, lang)
    keyboard = [[InlineKeyboardButton(TEXT[lang]["pay"], callback_data="show_payment")]]
    await q.edit_message_text(TEXT[lang]["welcome"], reply_markup=InlineKeyboardMarkup(keyboard))

async def show_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    card, holder = setting("card_number"), setting("card_holder")
    if not card or not holder:
        msg = tr(uid, "no_card")
    else:
        msg = tr(uid, "card").format(card=card, holder=holder)
    await q.message.reply_text(msg)
    await q.message.reply_text(tr(uid, "receipt"))

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if not is_admin(uid):
        await update.message.reply_text(tr(uid, "admin_only"))
        return
    lang = get_lang(uid)
    kb = [
        [InlineKeyboardButton(TEXT[lang]["set_card"], callback_data="admin_set_card")],
        [InlineKeyboardButton(TEXT[lang]["set_holder"], callback_data="admin_set_holder")],
        [InlineKeyboardButton(TEXT[lang]["show"], callback_data="admin_show")]
    ]
    await update.message.reply_text(TEXT[lang]["admin_panel"], reply_markup=InlineKeyboardMarkup(kb))

async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if not is_admin(q.from_user.id):
        await q.message.reply_text(tr(q.from_user.id, "admin_only"))
        return
    uid, lang = q.from_user.id, get_lang(q.from_user.id)
    if q.data == "admin_set_card":
        context.user_data["awaiting"] = "card_number"
        await q.message.reply_text(TEXT[lang]["ask_card"])
    elif q.data == "admin_set_holder":
        context.user_data["awaiting"] = "card_holder"
        await q.message.reply_text(TEXT[lang]["ask_holder"])
    elif q.data == "admin_show":
        await q.message.reply_text(TEXT[lang]["current"].format(
            card=setting("card_number") or "—", holder=setting("card_holder") or "—"
        ))

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    awaiting = context.user_data.get("awaiting")
    if is_admin(uid) and awaiting:
        value = update.message.text.strip()
        if not value:
            await update.message.reply_text("Bo‘sh qiymat yubormang.")
            return
        set_setting(awaiting, value)
        context.user_data.pop("awaiting", None)
        await update.message.reply_text(tr(uid, "saved"))
        return
    await update.message.reply_text(tr(uid, "need_receipt"))

async def handle_receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id
    if is_admin(uid):
        await update.message.reply_text("Administrator akkauntidan chek yuborilmadi.")
        return
    if not setting("card_number") or not setting("card_holder"):
        await update.message.reply_text(tr(uid, "no_card"))
        return
    with db() as c:
        cur = c.execute("INSERT INTO receipts(user_id,status) VALUES(?, 'pending')", (uid,))
        receipt_id = cur.lastrowid
    username = user.username or "yo‘q"
    name = user.full_name or "—"
    caption = tr(uid, "admin_caption").format(name=name, username=username, uid=uid)
    buttons = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Qabul qilish", callback_data=f"receipt_approve_{receipt_id}"),
        InlineKeyboardButton("❌ Rad etish", callback_data=f"receipt_reject_{receipt_id}")
    ]])
    try:
        if update.message.photo:
            await context.bot.send_photo(ADMIN_ID, update.message.photo[-1].file_id,
                                         caption=caption, reply_markup=buttons)
        elif update.message.document:
            await context.bot.send_document(ADMIN_ID, update.message.document.file_id,
                                            caption=caption, reply_markup=buttons)
        else:
            with db() as c:
                c.execute("UPDATE receipts SET status='rejected' WHERE id=?", (receipt_id,))
            await update.message.reply_text(tr(uid, "need_receipt"))
            return
        await update.message.reply_text(tr(uid, "received"))
    except Exception:
        log.exception("Could not forward receipt")
        with db() as c:
            c.execute("UPDATE receipts SET status='error' WHERE id=?", (receipt_id,))
        await update.message.reply_text("Chekni yuborishda xatolik yuz berdi. Keyinroq urinib ko‘ring.")

async def receipt_decision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if not is_admin(q.from_user.id):
        await q.message.reply_text(tr(q.from_user.id, "admin_only"))
        return
    _, decision, rid = q.data.split("_", 2)
    rid = int(rid)
    status = "approved" if decision == "approve" else "rejected"
    with db() as c:
        row = c.execute("SELECT user_id,status FROM receipts WHERE id=?", (rid,)).fetchone()
        if not row:
            await q.message.reply_text("Chek topilmadi.")
            return
        user_id, old_status = row
        if old_status != "pending":
            await q.message.reply_text(tr(ADMIN_ID, "already"))
            return
        c.execute("UPDATE receipts SET status=? WHERE id=?", (status, rid))
    await q.edit_message_reply_markup(reply_markup=None)
    admin_lang = get_lang(ADMIN_ID)
    await q.message.reply_text(TEXT[admin_lang]["approved_admin" if status == "approved" else "rejected_admin"])
    try:
        await context.bot.send_message(
            chat_id=user_id,
            text=tr(user_id, "approved" if status == "approved" else "rejected")
        )
    except Exception:
        log.exception("Could not notify user %s", user_id)

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Telegram ID: {update.effective_user.id}")

def main():
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN kiritilmagan. Tokenni muhit o‘zgaruvchisi sifatida sozlang.")
    db().close()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(language_callback, pattern=r"^lang_(uz|ru|en)$"))
    app.add_handler(CallbackQueryHandler(show_payment, pattern=r"^show_payment$"))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern=r"^admin_(set_card|set_holder|show)$"))
    app.add_handler(CallbackQueryHandler(receipt_decision, pattern=r"^receipt_(approve|reject)_\d+$"))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, handle_receipt))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    log.info("Bot started")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
