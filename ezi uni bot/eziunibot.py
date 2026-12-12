
import os
import sqlite3
import asyncio
from datetime import datetime

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB_NAME = "eziunibot.db"

# ============================================================
# YOUR PROFILE
# ============================================================

PROFILE_NAME = "Hamidreza (but you can call me Hamid)"
PROFILE_AGE = "19"
PROFILE_INSTAGRAM = "hamidreza_ov"

CREATOR_USERNAME = "Ezipy"
CREATOR_URL = "https://t.me/Ezipy"

PROFILE_BIO = {
    "fa": "خوش اومدی! از طریق همین ربات می‌تونی با من در ارتباط باشی.",
    "en": "Welcome! You can contact me through this bot.",
    "ru": "Добро пожаловать! Вы можете связаться со мной через этого бота.",
    "de": "Willkommen! Du kannst mich über diesen Bot kontaktieren.",
}

# ============================================================
# LANGUAGES
# ============================================================

LANGUAGES = {
    "fa": "🇮🇷 فارسی",
    "en": "🇬🇧 English",
    "ru": "🇷🇺 Русский",
    "de": "🇩🇪 Deutsch",
}

TEXTS = {
    "fa": {
        "choose_language": "🌐 لطفاً زبان ربات رو انتخاب کن:",
        "welcome": (
            "👋 سلام {name}!\n\n"
            "به پیام‌رسان شخصی حمید خوش اومدی.\n\n"
            "اینجا می‌تونی هر چیزی رو مستقیم برای حمید بفرستی:\n"
            "📝 متن\n"
            "📷 عکس\n"
            "🎥 ویدیو\n"
            "🎞 GIF\n"
            "📎 فایل\n"
            "🎤 ویس و پیام صوتی\n"
            "😀 استیکر و سایر پیام‌ها\n\n"
            "پیامت رو بفرست تا به حمید برسونمش."
        ),
        "about_button": "👤 معرفی من",
        "language_button": "🌐 تغییر زبان",
        "home_button": "🏠 منوی اصلی",
        "about_title": "👤 درباره من",
        "name": "نام",
        "age": "سن",
        "instagram": "اینستاگرام",
        "language_saved": "✅ زبان ربات روی فارسی تنظیم شد.",
        "message_sent": "✅ پیامت دریافت شد و برای حمید ارسال شد.",
        "delivery_failed": "❌ ارسال پیام ناموفق بود. لطفاً دوباره تلاش کن.",
        "creator": "⚡ ساخته شده توسط E Z I P Y",
    },

    "en": {
        "choose_language": "🌐 Please choose the bot language:",
        "welcome": (
            "👋 Hello {name}!\n\n"
            "Welcome to Hamid's personal messenger.\n\n"
            "You can send anything directly to Hamid:\n"
            "📝 Text\n"
            "📷 Photos\n"
            "🎥 Videos\n"
            "🎞 GIFs\n"
            "📎 Files\n"
            "🎤 Voice messages\n"
            "😀 Stickers and other messages\n\n"
            "Send your message and I'll deliver it to Hamid."
        ),
        "about_button": "👤 About me",
        "language_button": "🌐 Change language",
        "home_button": "🏠 Main menu",
        "about_title": "👤 About me",
        "name": "Name",
        "age": "Age",
        "instagram": "Instagram",
        "language_saved": "✅ The bot language is now English.",
        "message_sent": "✅ Your message was received and sent to Hamid.",
        "delivery_failed": "❌ Message delivery failed. Please try again.",
        "creator": "⚡ Created by E Z I P Y",
    },

    "ru": {
        "choose_language": "🌐 Пожалуйста, выберите язык бота:",
        "welcome": (
            "👋 Здравствуйте, {name}!\n\n"
            "Добро пожаловать в личный мессенджер Хамида.\n\n"
            "Вы можете отправлять Хамиду:\n"
            "📝 Текст\n"
            "📷 Фото\n"
            "🎥 Видео\n"
            "🎞 GIF\n"
            "📎 Файлы\n"
            "🎤 Голосовые сообщения\n"
            "😀 Стикеры и другие сообщения\n\n"
            "Отправьте сообщение, и я передам его Хамиду."
        ),
        "about_button": "👤 Обо мне",
        "language_button": "🌐 Изменить язык",
        "home_button": "🏠 Главное меню",
        "about_title": "👤 Обо мне",
        "name": "Имя",
        "age": "Возраст",
        "instagram": "Instagram",
        "language_saved": "✅ Язык бота установлен: русский.",
        "message_sent": "✅ Ваше сообщение получено и отправлено Хамиду.",
        "delivery_failed": "❌ Не удалось отправить сообщение. Попробуйте ещё раз.",
        "creator": "⚡ Создано E Z I P Y",
    },

    "de": {
        "choose_language": "🌐 Bitte wähle die Sprache des Bots:",
        "welcome": (
            "👋 Hallo {name}!\n\n"
            "Willkommen bei Hamids persönlichem Messenger.\n\n"
            "Du kannst Hamid Folgendes senden:\n"
            "📝 Text\n"
            "📷 Fotos\n"
            "🎥 Videos\n"
            "🎞 GIFs\n"
            "📎 Dateien\n"
            "🎤 Sprachnachrichten\n"
            "😀 Sticker und andere Nachrichten\n\n"
            "Sende deine Nachricht und ich leite sie an Hamid weiter."
        ),
        "about_button": "👤 Über mich",
        "language_button": "🌐 Sprache ändern",
        "home_button": "🏠 Hauptmenü",
        "about_title": "👤 Über mich",
        "name": "Name",
        "age": "Alter",
        "instagram": "Instagram",
        "language_saved": "✅ Die Botsprache ist jetzt Deutsch.",
        "message_sent": "✅ Deine Nachricht wurde empfangen und an Hamid gesendet.",
        "delivery_failed": "❌ Nachricht konnte nicht zugestellt werden.",
        "creator": "⚡ Erstellt von E Z I P Y",
    },
}


def get_text(language, key):
    language = language if language in TEXTS else "fa"
    return TEXTS[language][key]


# ============================================================
# DATABASE
# ============================================================

def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():

    with get_connection() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT,
                username TEXT,
                first_seen TEXT,
                last_seen TEXT,
                language TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                message_text TEXT,
                sent_at TEXT,
                direction TEXT DEFAULT 'incoming'
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS reply_map (
                admin_message_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                user_message_id INTEGER
            )
        """)

        user_columns = {
            row[1] for row in db.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        if "language" not in user_columns:
            db.execute(
                "ALTER TABLE users ADD COLUMN language TEXT"
            )

        message_columns = {
            row[1] for row in db.execute(
                "PRAGMA table_info(messages)"
            ).fetchall()
        }

        if "direction" not in message_columns:
            db.execute("""
                ALTER TABLE messages
                ADD COLUMN direction TEXT DEFAULT 'incoming'
            """)

        reply_columns = {
            row[1] for row in db.execute(
                "PRAGMA table_info(reply_map)"
            ).fetchall()
        }

        if "user_message_id" not in reply_columns:
            db.execute("""
                ALTER TABLE reply_map
                ADD COLUMN user_message_id INTEGER
            """)


def save_user(user):

    now = datetime.now().astimezone().isoformat()

    with get_connection() as db:

        is_new = db.execute(
            "SELECT user_id FROM users WHERE user_id = ?",
            (user.id,)
        ).fetchone() is None

        db.execute("""
            INSERT INTO users (
                user_id, first_name, username, first_seen, last_seen
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(user_id) DO UPDATE SET
                first_name = excluded.first_name,
                username = excluded.username,
                last_seen = excluded.last_seen
        """, (
            user.id,
            user.first_name,
            user.username,
            now,
            now
        ))

    return is_new


def set_user_language(user_id, language):

    if language not in LANGUAGES:
        return

    with get_connection() as db:
        db.execute(
            "UPDATE users SET language = ? WHERE user_id = ?",
            (language, user_id)
        )


def get_user_language(user_id):

    with get_connection() as db:
        result = db.execute(
            "SELECT language FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()

    if result and result[0] in LANGUAGES:
        return result[0]

    return None


def save_message(user_id, text, direction="incoming"):

    now = datetime.now().astimezone().isoformat()

    with get_connection() as db:
        db.execute("""
            INSERT INTO messages (
                user_id, message_text, sent_at, direction
            )
            VALUES (?, ?, ?, ?)
        """, (user_id, text, now, direction))


def save_reply_map(admin_message_id, user_id, user_message_id):

    with get_connection() as db:
        db.execute("""
            INSERT OR REPLACE INTO reply_map (
                admin_message_id, user_id, user_message_id
            )
            VALUES (?, ?, ?)
        """, (admin_message_id, user_id, user_message_id))


def get_reply_target(admin_message_id):

    with get_connection() as db:
        result = db.execute("""
            SELECT user_id, user_message_id
            FROM reply_map
            WHERE admin_message_id = ?
        """, (admin_message_id,)).fetchone()

    return result if result else (None, None)


def get_stats():

    with get_connection() as db:

        users = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        messages = db.execute(
            "SELECT COUNT(*) FROM messages"
        ).fetchone()[0]

    return users, messages


def get_recent_users():

    with get_connection() as db:
        return db.execute("""
            SELECT user_id, first_name, username, first_seen
            FROM users
            ORDER BY first_seen DESC
            LIMIT 10
        """).fetchall()


def find_user(user_id):

    with get_connection() as db:
        return db.execute("""
            SELECT user_id, first_name, username, first_seen, last_seen
            FROM users
            WHERE user_id = ?
        """, (user_id,)).fetchone()


def get_all_user_ids():

    with get_connection() as db:
        return [
            row[0] for row in db.execute(
                "SELECT user_id FROM users WHERE user_id != ?",
                (ADMIN_ID,)
            ).fetchall()
        ]


def get_recent_chats():

    with get_connection() as db:
        return db.execute("""
            SELECT users.user_id, users.first_name, users.username,
                   MAX(messages.sent_at)
            FROM messages
            JOIN users ON users.user_id = messages.user_id
            GROUP BY users.user_id
            ORDER BY MAX(messages.sent_at) DESC
            LIMIT 10
        """).fetchall()


def get_conversation(user_id):

    with get_connection() as db:
        return db.execute("""
            SELECT message_text, direction, sent_at
            FROM messages
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 10
        """, (user_id,)).fetchall()


# ============================================================
# KEYBOARDS
# ============================================================

def creator_button(language="fa"):

    return InlineKeyboardButton(
        get_text(language, "creator"),
        url=CREATOR_URL
    )


def language_keyboard():

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(LANGUAGES["fa"], callback_data="lang:fa")],
        [InlineKeyboardButton(LANGUAGES["en"], callback_data="lang:en")],
        [InlineKeyboardButton(LANGUAGES["ru"], callback_data="lang:ru")],
        [InlineKeyboardButton(LANGUAGES["de"], callback_data="lang:de")],
        [creator_button("fa")],
    ])


def user_keyboard(language):

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                get_text(language, "about_button"),
                callback_data="user:about"
            )
        ],
        [
            InlineKeyboardButton(
                get_text(language, "language_button"),
                callback_data="user:language"
            )
        ],
        [creator_button(language)],
    ])


def user_home_keyboard(language):

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                get_text(language, "home_button"),
                callback_data="user:home"
            )
        ],
        [creator_button(language)],
    ])


def admin_keyboard():

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📊 آمار ربات", callback_data="admin:stats"),
            InlineKeyboardButton("👥 کاربران", callback_data="admin:users"),
        ],
        [
            InlineKeyboardButton("📨 پیام‌ها", callback_data="admin:messages"),
            InlineKeyboardButton("🔍 جستجوی کاربر", callback_data="admin:search"),
        ],
        [
            InlineKeyboardButton("📢 ارسال همگانی", callback_data="admin:broadcast"),
        ],
    ])


def back_keyboard():

    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🔙 بازگشت", callback_data="admin:home")
    ]])


def conversation_keyboard(user_id):

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "💬 پاسخ از پنل",
                callback_data=f"reply:{user_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🔙 بازگشت به پیام‌ها",
                callback_data="admin:messages"
            )
        ],
    ])


# ============================================================
# PROFILE
# ============================================================

def build_welcome_text(user, language):

    return get_text(language, "welcome").format(
        name=user.first_name
    )


def build_about_text(language):

    language = language if language in LANGUAGES else "fa"

    instagram = PROFILE_INSTAGRAM.strip().lstrip("@")
    instagram_url = f"https://www.instagram.com/{instagram}/"

    return (
        f"{get_text(language, 'about_title')}\n\n"
        f"👤 {get_text(language, 'name')}: {PROFILE_NAME}\n"
        f"🎂 {get_text(language, 'age')}: {PROFILE_AGE}\n"
        f"📸 {get_text(language, 'instagram')}: @{instagram}\n"
        f"🔗 {instagram_url}\n\n"
        f"{PROFILE_BIO[language]}"
    )


# ============================================================
# MESSAGE TYPE
# ============================================================

def get_message_type(message):

    if message.text is not None:
        return "Text"

    if message.photo:
        return "Photo"

    if message.animation:
        return "GIF / Animation"

    if message.video:
        return "Video"

    if message.video_note:
        return "Video Note"

    if message.voice:
        return "Voice Message"

    if message.audio:
        return "Audio"

    if message.document:
        return "Document / File"

    if message.sticker:
        return "Sticker"

    if message.contact:
        return "Contact"

    if message.location or message.venue:
        return "Location"

    if message.poll:
        return "Poll"

    if message.dice:
        return "Dice"

    if message.game:
        return "Game"

    return "Other Message"


def get_saved_message_text(message):

    if message.text is not None:
        return message.text

    caption = message.caption or ""

    return f"[{get_message_type(message)}] {caption}".strip()


# ============================================================
# START
# ============================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    context.user_data.clear()

    is_new = save_user(user)

    if user.id == ADMIN_ID:

        await update.message.reply_text(
            "⚙️ پنل مدیریت Eziuni Bot",
            reply_markup=admin_keyboard()
        )

        return

    if is_new:

        username = f"@{user.username}" if user.username else "ندارد"

        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                "🆕 کاربر جدید وارد پیام‌رسان شخصی حمید شد!\n\n"
                f"👤 نام: {user.full_name}\n"
                f"🔹 Username: {username}\n"
                f"🆔 ID: {user.id}"
            )
        )

    language = get_user_language(user.id)

    if language is None:

        await update.message.reply_text(
            "👋 به پیام‌رسان شخصی حمید خوش اومدی!\n\n"
            "اینجا می‌تونی متن، عکس، ویدیو، GIF، فایل، ویس و "
            "هر پیام دیگه‌ای رو برای حمید بفرستی.\n\n"
            "پیامت مستقیماً به حمید منتقل می‌شه.\n\n"
            "🌐 لطفاً زبان ربات رو انتخاب کن:",
            reply_markup=language_keyboard()
        )

        return

    await update.message.reply_text(
        build_welcome_text(user, language),
        reply_markup=user_keyboard(language)
    )


# ============================================================
# USER CALLBACKS
# ============================================================

async def button_callbacks(update, context):

    query = update.callback_query
    action = query.data or ""

    if action.startswith("lang:"):

        language = action.split(":", 1)[1]

        if language not in LANGUAGES:
            await query.answer("Invalid language", show_alert=True)
            return

        set_user_language(query.from_user.id, language)

        await query.answer()

        await query.edit_message_text(
            get_text(language, "language_saved")
            + "\n\n"
            + build_welcome_text(query.from_user, language),
            reply_markup=user_keyboard(language)
        )

        return

    if action == "user:about":

        language = get_user_language(query.from_user.id) or "fa"

        await query.answer()

        await query.edit_message_text(
            build_about_text(language),
            reply_markup=user_home_keyboard(language)
        )

        return

    if action == "user:language":

        language = get_user_language(query.from_user.id) or "fa"

        await query.answer()

        await query.edit_message_text(
            get_text(language, "choose_language"),
            reply_markup=language_keyboard()
        )

        return

    if action == "user:home":

        language = get_user_language(query.from_user.id) or "fa"

        await query.answer()

        await query.edit_message_text(
            build_welcome_text(query.from_user, language),
            reply_markup=user_keyboard(language)
        )

        return

    await admin_callbacks(update, context)


# ============================================================
# CONVERSATION
# ============================================================

async def show_conversation(query, user_id):

    user = find_user(user_id)

    if not user:

        await query.edit_message_text(
            "❌ کاربر پیدا نشد.",
            reply_markup=back_keyboard()
        )

        return

    messages = get_conversation(user_id)

    text = (
        "💬 گفت‌وگو با کاربر\n\n"
        f"👤 نام: {user[1]}\n"
        f"🆔 ID: {user_id}\n"
        "──────────────\n"
    )

    for msg, direction, sent_at in reversed(messages):

        label = "👤 کاربر" if direction == "incoming" else "🛡 مدیر"

        text += (
            f"\n{label}:\n"
            f"{(msg or '[بدون متن]')[:400]}\n"
            f"🕒 {sent_at[:19]}\n"
            "──────────────\n"
        )

    if not messages:
        text += "\nهنوز پیامی ثبت نشده است."

    await query.edit_message_text(
        text[:4000],
        reply_markup=conversation_keyboard(user_id)
    )


# ============================================================
# ADMIN CALLBACKS
# ============================================================

async def admin_callbacks(update, context):

    query = update.callback_query

    if query.from_user.id != ADMIN_ID:

        await query.answer(
            "دسترسی غیرمجاز!",
            show_alert=True
        )

        return

    await query.answer()

    action = query.data

    if action == "admin:home":

        context.user_data.clear()

        await query.edit_message_text(
            "⚙️ پنل مدیریت Eziuni Bot",
            reply_markup=admin_keyboard()
        )

    elif action == "admin:stats":

        users, messages = get_stats()

        await query.edit_message_text(
            "📊 آمار ربات\n\n"
            f"👥 کاربران: {users}\n"
            f"📩 پیام‌ها: {messages}",
            reply_markup=back_keyboard()
        )

    elif action == "admin:users":

        users = get_recent_users()

        text = "👥 آخرین کاربران:\n\n"

        for uid, name, username, first_seen in users:

            username = f"@{username}" if username else "ندارد"

            text += (
                f"👤 {name}\n"
                f"🔹 {username}\n"
                f"🆔 {uid}\n"
                "──────────────\n"
            )

        if not users:
            text += "هنوز کاربری ثبت نشده است."

        await query.edit_message_text(
            text[:4000],
            reply_markup=back_keyboard()
        )

    elif action == "admin:messages":

        chats = get_recent_chats()

        keyboard = []

        for uid, name, username, latest in chats:

            keyboard.append([
                InlineKeyboardButton(
                    f"👤 {name} | {uid}",
                    callback_data=f"chat:{uid}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "🔙 بازگشت",
                callback_data="admin:home"
            )
        ])

        await query.edit_message_text(
            "📨 گفت‌وگوهای اخیر\n\n"
            "برای مشاهده پیام‌ها، کاربر رو انتخاب کن:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif action.startswith("chat:"):

        user_id = int(action.split(":")[1])

        await show_conversation(query, user_id)

    elif action.startswith("reply:"):

        user_id = int(action.split(":")[1])

        if not find_user(user_id):

            await query.edit_message_text(
                "کاربر پیدا نشد.",
                reply_markup=back_keyboard()
            )

            return

        context.user_data.clear()

        context.user_data["admin_action"] = "reply"
        context.user_data["reply_user_id"] = user_id

        await query.edit_message_text(
            "💬 متن پاسخ رو ارسال کن:",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton(
                    "❌ لغو",
                    callback_data=f"chat:{user_id}"
                )
            ]])
        )

    elif action == "admin:search":

        context.user_data.clear()
        context.user_data["admin_action"] = "search"

        await query.edit_message_text(
            "🔍 Telegram ID کاربر رو بفرست:",
            reply_markup=back_keyboard()
        )

    elif action == "admin:broadcast":

        context.user_data.clear()
        context.user_data["admin_action"] = "broadcast"

        await query.edit_message_text(
            "📢 متن پیام همگانی رو بفرست:",
            reply_markup=back_keyboard()
        )

    elif action == "admin:broadcast:confirm":

        text = context.user_data.get("broadcast_text")

        if not text:

            await query.edit_message_text(
                "پیامی برای ارسال وجود ندارد.",
                reply_markup=admin_keyboard()
            )

            return

        user_ids = get_all_user_ids()

        sent = 0
        failed = 0

        await query.edit_message_text("⏳ در حال ارسال...")

        for uid in user_ids:

            try:

                await context.bot.send_message(
                    chat_id=uid,
                    text=text
                )

                sent += 1
                await asyncio.sleep(0.05)

            except TelegramError:

                failed += 1

        context.user_data.clear()

        await query.edit_message_text(
            f"✅ ارسال تمام شد!\n\n"
            f"موفق: {sent}\n"
            f"ناموفق: {failed}",
            reply_markup=back_keyboard()
        )

    elif action == "admin:broadcast:cancel":

        context.user_data.clear()

        await query.edit_message_text(
            "❌ ارسال لغو شد.",
            reply_markup=admin_keyboard()
        )


# ============================================================
# ADMIN TEXT HANDLER
# ============================================================

async def admin_text(update, context):

    message = update.message
    message_text = message.text

    # Direct reply to a user's original message.
    if message.reply_to_message:

        target_user_id, original_user_message_id = get_reply_target(
            message.reply_to_message.message_id
        )

        if target_user_id:

            try:

                send_args = {
                    "chat_id": target_user_id,
                    "text": message_text,
                }

                if original_user_message_id is not None:

                    send_args["reply_to_message_id"] = original_user_message_id
                    send_args["allow_sending_without_reply"] = True

                await context.bot.send_message(**send_args)

                save_message(
                    target_user_id,
                    message_text,
                    "outgoing"
                )

                await message.reply_text(
                    "✅ پاسخ ارسال شد."
                )

            except TelegramError as error:

                await message.reply_text(
                    f"❌ ارسال ناموفق بود.\n{error}"
                )

            return

    action = context.user_data.get("admin_action")

    if action == "reply":

        user_id = context.user_data.get("reply_user_id")

        if not user_id or not find_user(user_id):

            context.user_data.clear()
            await message.reply_text("کاربر پیدا نشد.")
            return

        try:

            await context.bot.send_message(
                chat_id=user_id,
                text=message_text
            )

            save_message(user_id, message_text, "outgoing")

            await message.reply_text("✅ پاسخ ارسال شد.")

        except TelegramError:

            await message.reply_text("❌ ارسال ناموفق بود.")

        context.user_data.clear()

    elif action == "search":

        try:
            user_id = int(message_text.strip())

        except ValueError:

            await message.reply_text("لطفاً یک ID عددی ارسال کن.")
            return

        user = find_user(user_id)
        context.user_data.clear()

        if user:

            text = (
                f"👤 نام: {user[1]}\n"
                f"🆔 ID: {user[0]}\n"
                f"Username: {user[2] or 'ندارد'}"
            )

            keyboard = InlineKeyboardMarkup([[
                InlineKeyboardButton(
                    "💬 مشاهده گفت‌وگو",
                    callback_data=f"chat:{user_id}"
                )
            ]])

        else:

            text = "❌ کاربر پیدا نشد."
            keyboard = admin_keyboard()

        await message.reply_text(text, reply_markup=keyboard)

    elif action == "broadcast":

        context.user_data["broadcast_text"] = message_text
        context.user_data["admin_action"] = None

        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "✅ تأیید و ارسال",
                    callback_data="admin:broadcast:confirm"
                )
            ],
            [
                InlineKeyboardButton(
                    "❌ لغو",
                    callback_data="admin:broadcast:cancel"
                )
            ],
        ])

        await message.reply_text(
            "📢 پیش‌نمایش پیام:\n\n"
            f"{message_text}\n\n"
            "ارسال رو تأیید می‌کنی؟",
            reply_markup=keyboard
        )

    else:

        await message.reply_text(
            "برای پاسخ به کاربر، روی اعلان یا محتوای کپی‌شدهٔ او Reply بزن.\n"
            "برای پنل مدیریت از /start استفاده کن."
        )


# ============================================================
# USER MESSAGE HANDLER
# ALL TELEGRAM MESSAGE TYPES
# ============================================================

async def receive_message(update, context):

    user = update.effective_user
    message = update.message

    save_user(user)

    message_type = get_message_type(message)
    saved_text = get_saved_message_text(message)

    save_message(
        user.id,
        saved_text,
        "incoming"
    )

    username = f"@{user.username}" if user.username else "ندارد"

    notification = await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            "📩 پیام جدید در پیام‌رسان شخصی حمید!\n\n"
            f"👤 نام: {user.full_name}\n"
            f"🔹 Username: {username}\n"
            f"🆔 ID: {user.id}\n"
            f"📎 نوع پیام: {message_type}\n\n"
            "↩️ برای پاسخ، روی اعلان یا محتوای کپی‌شده Reply بزن."
        )
    )

    save_reply_map(
        notification.message_id,
        user.id,
        message.message_id
    )

    try:

        copied_message = await context.bot.copy_message(
            chat_id=ADMIN_ID,
            from_chat_id=user.id,
            message_id=message.message_id
        )

        save_reply_map(
            copied_message.message_id,
            user.id,
            message.message_id
        )

    except TelegramError as error:

        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                "⚠️ کپی پیام ناموفق بود.\n"
                f"User ID: {user.id}\n"
                f"Message ID: {message.message_id}\n"
                f"Error: {error}"
            )
        )

        language = get_user_language(user.id) or "fa"

        await message.reply_text(
            get_text(language, "delivery_failed")
        )

        return

    language = get_user_language(user.id) or "fa"

    await message.reply_text(
        get_text(language, "message_sent")
    )


# ============================================================
# MAIN
# ============================================================

def main():

    if not TOKEN:
        raise ValueError("BOT_TOKEN not found in .env")

    if not ADMIN_ID:
        raise ValueError("ADMIN_ID not found in .env")

    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CallbackQueryHandler(
            button_callbacks,
            pattern=r"^(admin:|chat:|reply:|lang:|user:)"
        )
    )

    # Admin text messages.
    app.add_handler(
        MessageHandler(
            filters.TEXT
            & ~filters.COMMAND
            & filters.User(user_id=ADMIN_ID),
            admin_text
        )
    )

    # All user messages except commands.
    app.add_handler(
        MessageHandler(
            filters.ALL
            & ~filters.COMMAND
            & ~filters.User(user_id=ADMIN_ID),
            receive_message
        )
    )

    print("Eziuni Bot is running!")
    print("Database initialized successfully!")
    print("Admin panel is ready!")
    print("Multi-language support enabled!")
    print("Media forwarding enabled!")
    print("Creator button enabled: @Ezipy")

    app.run_polling()


if __name__ == "__main__":
    main()
