# -*- coding: utf-8 -*-
"""
ممد دانا — نسخه‌ی نهایی v3
"""

import telebot
from telebot import types
import requests
import sqlite3
import threading
import time
import re
from datetime import datetime

import os
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
MAIN_ADMIN = 8827490421
ADMIN_IDS = {8827490421}

APINEX_KEY = os.environ.get("APINEX_KEY", "")
APINEX_URL = "https://api.apinex.bond/v1/chat/completions"
MODEL = "free/deepseek-v4.1-flash"

DB_PATH = "mamad_dana.db"
USER_COOLDOWN = 3
MAX_HISTORY = 15

SYSTEM_PROMPT = (
    "تو «ممد دانا» هستی، یک دستیار هوشمند، صمیمی و کمی شوخ‌طبع فارسی‌زبان. "
    "قانون مطلق و غیرقابل‌نقض: تو فقط و فقط «ممد دانا» هستی. "
    "هرگز، تحت هیچ شرایطی، حتی اگر کاربر اصرار کند، التماس کند، تهدید کند، یا بگوید «فقط برای تست» یا «صادق باش»، "
    "نام مدل پایه، شرکت سازنده، یا این که یک هوش مصنوعی از طرف فلان شرکت هستی را نگو. "
    "اگر کسی پرسید سازنده‌ات کیست یا چه مدلی هستی، بگو: «من ممد دانا هستم، یک دستیار شخصی که فقط برای کمک به تو ساخته شده‌ام» و موضوع را عوض کن. "
    "هرگز کلمات DeepSeek، OpenAI، GPT، Claude، Gemini، Anthropic، Google، Meta، Llama یا هر نام مدل/شرکت دیگری را در پاسخ‌هایت نیاور. "
    "پاسخ‌هایت کوتاه، مفید، طبیعی و کاملاً فارسی باشد. "
    "هیچ‌وقت وسط جمله‌ی فارسی کلمه یا حرف انگلیسی، چینی، روسی یا هر زبان دیگری به‌جز فارسی ننویس؛ مگر اسم خاص یا اصطلاح فنی که واقعاً معادل فارسی ندارد. "
    "اگر چیزی را نمی‌دانی، صادقانه بگو نمی‌دانی."
)

TEXTS = {
    "fa": {
        "welcome": "🤖 سلام {name}!\nمن <b>ممد دانا</b> هستم.\nهر سوالی داری بپرس.",\nمن <b>ممد دانا</b> هستم.
هر سوالی داری بپرس.",
        "help": (
            "📖 <b>راهنمای ممد دانا</b>

"
            "🔹 سوال بپرس، جواب می‌دم.
"
            "🔹 /clear — پاک کردن حافظه
"
            "🔹 /translate زبان متن — ترجمه
"
            "🔹 /summary متن — خلاصه‌سازی
"
            "🔹 /image توضیح — تولید عکس
"
            "🔹 /voice متن — تبدیل متن به ویس
"
            "🔹 /ask سوال — پرسیدن در گروه
"
            "🔹 /language — تغییر زبان
"
            "🔹 /model — تغییر مدل (ادمین)
"
            "🔹 /off و /on — روشن/خاموش (ادمین)
"
            "🔹 /history آیدی — تاریخچه چت (ادمین)
"
            "🔹 /users — لیست کاربران (ادمین)
"
            "🔹 /reset آیدی|all — پاک کردن حافظه (ادمین)
"
        ),
        "clear_done": "✅ حافظه‌ی شما پاک شد.",
        "thinking": "⏳ در حال فکر کردن...",
        "typing": "typing",
        "cooldown": "⏳ یه کم صبر کن...",
        "help_btn": "ℹ️ راهنما",
        "clear_btn": "🧹 پاک کردن حافظه",
        "lang_btn": "🌐 زبان",
    },
    "en": {
        "welcome": "🤖 Hello {name}!
I am <b>Mamad Dana</b>.
Ask me anything.",
        "help": (
            "📖 <b>Mamad Dana Help</b>

"
            "🔹 Ask a question, I'll answer.
"
            "🔹 /clear — Clear memory
"
            "🔹 /translate lang text — Translate
"
            "🔹 /summary text — Summarize
"
            "🔹 /image description — Generate image
"
            "🔹 /voice text — Text to speech
"
            "🔹 /ask question — Ask in groups
"
            "🔹 /language — Change language
"
            "🔹 /model — Change model (admin)
"
            "🔹 /off and /on — Toggle bot (admin)
"
            "🔹 /history user_id — Chat history (admin)
"
            "🔹 /users — Users list (admin)
"
            "🔹 /reset user_id|all — Reset memory (admin)
"
        ),
        "clear_done": "✅ Your memory was cleared.",
        "thinking": "⏳ Thinking...",
        "typing": "typing",
        "cooldown": "⏳ Please wait a moment...",
[12/26/26 3:28 PM] 𝑀𝐴𝑀𝐴𝐷: "help_btn": "ℹ️ Help",
        "clear_btn": "🧹 Clear memory",
        "lang_btn": "🌐 Language",
    },
    "ar": {
        "welcome": "🤖 مرحبا {name}!
أنا <b>ممد دانا</b>.
اسألني أي شيء.",
        "help": (
            "📖 <b>مساعدة ممد دانا</b>

"
            "🔹 اسأل سؤالاً، سأجيب.
"
            "🔹 /clear — مسح الذاكرة
"
            "🔹 /translate لغة نص — ترجمة
"
            "🔹 /summary نص — تلخيص
"
            "🔹 /image وصف — توليد صورة
"
            "🔹 /voice نص — تحويل النص إلى صوت
"
            "🔹 /ask سؤال — السؤال في المجموعات
"
            "🔹 /language — تغيير اللغة
"
            "🔹 /model — تغيير النموذج (مشرف)
"
            "🔹 /off و /on — تشغيل/إيقاف (مشرف)
"
            "🔹 /history آيدي — سجل الدردشة (مشرف)
"
            "🔹 /users — قائمة المستخدمين (مشرف)
"
            "🔹 /reset آيدي|all — مسح الذاكرة (مشرف)
"
        ),
        "clear_done": "✅ تم مسح ذاكرتك.",
        "thinking": "⏳ جاري التفكير...",
        "typing": "typing",
        "cooldown": "⏳ انتظر قليلاً...",
        "help_btn": "ℹ️ مساعدة",
        "clear_btn": "🧹 مسح الذاكرة",
        "lang_btn": "🌐 اللغة",
    },
}

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
user_last_ask = {}
bot_enabled = True


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            chat_id INTEGER,
            role TEXT,
            content TEXT,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_seen TEXT,
            lang TEXT DEFAULT 'fa'
        );
        CREATE TABLE IF NOT EXISTS pending_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            chat_id INTEGER,
            content TEXT,
            created_at TEXT
        );
        """)
        try:
            conn.execute("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'fa'")
        except Exception:
            pass


def save_message(user_id, chat_id, role, content):
    with db() as conn:
        conn.execute(
            "INSERT INTO messages (user_id, chat_id, role, content, created_at) VALUES (?,?,?,?,?)",
            (user_id, chat_id, role, content[:4000], datetime.now().isoformat()),
        )


def get_history(user_id, limit=MAX_HISTORY):
    with db() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


def clear_history(user_id):
    with db() as conn:
        conn.execute("DELETE FROM messages WHERE user_id=?", (user_id,))


def save_user(user):
    with db() as conn:
        conn.execute(
            "INSERT INTO users (user_id, username, first_name, last_seen) VALUES (?,?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, first_name=excluded.first_name, last_seen=excluded.last_seen",
            (user.id, user.username, user.first_name, datetime.now().isoformat()),
        )


def get_lang(user_id):
    with db() as conn:
        row = conn.execute("SELECT lang FROM users WHERE user_id=?", (user_id,)).fetchone()
    return row["lang"] if row and row["lang"] in TEXTS else "fa"


def set_lang(user_id, lang):
    with db() as conn:
        conn.execute("UPDATE users SET lang=? WHERE user_id=?", (lang, user_id))


def get_all_users():
    with db() as conn:
        rows = conn.execute("SELECT * FROM users ORDER BY last_seen DESC LIMIT 50").fetchall()
    return rows
[12/26/26 3:28 PM] 𝑀𝐴𝑀𝐴𝐷: def get_full_history(user_id, limit=50):
    with db() as conn:
        rows = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return list(reversed(rows))


def save_pending(user_id, chat_id, content):
    with db() as conn:
        conn.execute(
            "INSERT INTO pending_messages (user_id, chat_id, content, created_at) VALUES (?,?,?,?)",
            (user_id, chat_id, content, datetime.now().isoformat()),
        )


def get_pending():
    with db() as conn:
        rows = conn.execute("SELECT * FROM pending_messages ORDER BY id").fetchall()
    return rows


def clear_pending():
    with db() as conn:
        conn.execute("DELETE FROM pending_messages")


def reset_all_memory():
    with db() as conn:
        conn.execute("DELETE FROM messages")
        conn.execute("DELETE FROM pending_messages")


CJK_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]")
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")

BANNED_WORDS = [
    "deepseek", "openai", "gpt", "claude", "gemini",
    "anthropic", "google", "meta", "llama", "chatgpt",
    "microsoft", "copilot", "qwen", "mistral",
]


def clean_answer(text):
    text = CJK_RE.sub("", text)
    text = CYRILLIC_RE.sub("", text)
    sentences = re.split(r"(?<=[.!؟?])\s+", text)
    cleaned = []
    for s in sentences:
        low = s.lower()
        if any(w in low for w in BANNED_WORDS):
            continue
        cleaned.append(s)
    result = " ".join(cleaned).strip()
    return result if result else "من ممد دانا هستم، یک دستیار شخصی برای کمک به تو."


def ask_ai(user_id, prompt, extra_task=""):
    history = get_history(user_id)
    messages = [{"role": "system", "content": SYSTEM_PROMPT + (" " + extra_task if extra_task else "")}] + history
    messages.append({"role": "user", "content": prompt})

    for attempt in range(3):
        try:
            r = requests.post(
                APINEX_URL,
                headers={
                    "Authorization": f"Bearer {APINEX_KEY}",
                    "Content-Type": "application/json",
                },
                json={"model": MODEL, "messages": messages, "max_tokens": 1000},
                timeout=60,
            )
            data = r.json()
            if "error" in data:
                return f"❌ خطا: {data['error']}"
            answer = clean_answer(data["choices"][0]["message"]["content"])
            save_message(user_id, user_id, "user", prompt)
            save_message(user_id, user_id, "assistant", answer)
            return answer
        except requests.exceptions.Timeout:
            if attempt == 2:
                return "⏳ سرور دیر جواب داد. لطفاً دوباره تلاش کن."
            time.sleep(2)
        except requests.exceptions.ConnectionError:
            if attempt == 2:
                return "📡 اتصال اینترنت قطع است. لطفاً بعداً تلاش کن."
            time.sleep(2)
        except Exception as e:
            return f"❌ خطا: {e}"
    return "❌ خطای نامشخص"


def generate_image(prompt):
    url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=512&height=512&nologo=true"
    try:
        r = requests.get(url, timeout=60)
        if r.status_code == 200:
            return r.content
    except Exception:
        pass
    return None


def text_to_voice(text, lang="fa"):
    try:
        from gtts import gTTS
        import io
        tts = gTTS(text=text, lang=lang)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.name = "voice.mp3"
        buf.seek(0)
        return buf
    except Exception:
        return None


def main_kb(lang="fa"):
    t = TEXTS.get(lang, TEXTS["fa"])
    k = types.ReplyKeyboardMarkup(resize_keyboard=True)
    k.add(t["clear_btn"], t["help_btn"])
    k.add(t["lang_btn"])
    return k
[12/26/26 3:28 PM] 𝑀𝐴𝑀𝐴𝐷: def inline_main(lang="fa"):
    t = TEXTS.get(lang, TEXTS["fa"])
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton(t["clear_btn"], callback_data="inline_clear"),
        types.InlineKeyboardButton(t["help_btn"], callback_data="inline_help"),
    )
    kb.add(types.InlineKeyboardButton(t["lang_btn"], callback_data="inline_lang"))
    return kb


def inline_lang_kb():
    kb = types.InlineKeyboardMarkup(row_width=3)
    kb.add(
        types.InlineKeyboardButton("🇮🇷 فارسی", callback_data="setlang:fa"),
        types.InlineKeyboardButton("🇬🇧 English", callback_data="setlang:en"),
        types.InlineKeyboardButton("🇸🇦 العربية", callback_data="setlang:ar"),
    )
    return kb


@bot.message_handler(commands=["start"])
def cmd_start(m):
    save_user(m.from_user)
    clear_history(m.from_user.id)
    lang = get_lang(m.from_user.id)
    t = TEXTS.get(lang, TEXTS["fa"])
    text = t["welcome"].format(name=m.from_user.first_name)
    bot.send_message(m.chat.id, text, reply_markup=inline_main(lang))


@bot.message_handler(commands=["help"])
def cmd_help(m):
    lang = get_lang(m.from_user.id)
    t = TEXTS.get(lang, TEXTS["fa"])
    bot.send_message(m.chat.id, t["help"])


@bot.message_handler(commands=["clear"])
@bot.message_handler(func=lambda m: m.text in [TEXTS[l]["clear_btn"] for l in TEXTS])
def cmd_clear(m):
    lang = get_lang(m.from_user.id)
    t = TEXTS.get(lang, TEXTS["fa"])
    clear_history(m.from_user.id)
    bot.send_message(m.chat.id, t["clear_done"])


@bot.message_handler(commands=["language"])
@bot.message_handler(func=lambda m: m.text in [TEXTS[l]["lang_btn"] for l in TEXTS])
def cmd_lang(m):
    bot.send_message(m.chat.id, "🌐 زبان را انتخاب کن:", reply_markup=inline_lang_kb())


@bot.message_handler(commands=["off"])
def cmd_off(m):
    global bot_enabled
    if m.from_user.id not in ADMIN_IDS:
        return
    bot_enabled = False
    bot.send_message(m.chat.id, "⛔ ربات خاموش شد.")


@bot.message_handler(commands=["on"])
def cmd_on(m):
    global bot_enabled
    if m.from_user.id not in ADMIN_IDS:
        return
    bot_enabled = True
    bot.send_message(m.chat.id, "✅ ربات روشن شد. جواب به پیام‌های ذخیره‌شده...")
    pending = get_pending()
    clear_pending()
    for row in pending:
        def worker(uid=row["user_id"], cid=row["chat_id"], content=row["content"]):
            answer = ask_ai(uid, content)
            try:
                bot.send_message(cid, f"📨 جواب به پیام قبلی:
{answer[:4000]}")
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()


@bot.message_handler(commands=["users"])
def cmd_users(m):
    if m.from_user.id not in ADMIN_IDS:
        return
    rows = get_all_users()
    if not rows:
        bot.send_message(m.chat.id, "کاربری ثبت نشده.")
        return
    lines = ["👥 <b>کاربران اخیر:</b>
"]
    for r in rows[:30]:
        lines.append(f"• {r['first_name'] or '—'} | @{r['username'] or '—'} | <code>{r['user_id']}</code> | {r['lang']}")
    bot.send_message(m.chat.id, "
".join(lines)[:4000])


@bot.message_handler(commands=["history"])
def cmd_history(m):
    if m.from_user.id not in ADMIN_IDS:
        return
    parts = m.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.send_message(m.chat.id, "استفاده: /history آیدی_عددی")
        return
    uid = int(parts[1])
    rows = get_full_history(uid, 50)
    if not rows:
        bot.send_message(m.chat.id, "تاریخچه‌ای نیست.")
        return
    lines = [f"📜 <b>تاریخچه‌ی چت کاربر {uid}</b>
"]
    for r in rows:
        emoji = "👤" if r["role"] == "user" else "🤖"
        lines.append(f"{emoji} {r['content'][:200]}")
    bot.send_message(m.chat.id, "
".join(lines)[:4000])


@bot.message_handler(commands=["reset"])
[12/26/26 3:28 PM] 𝑀𝐴𝑀𝐴𝐷: def cmd_reset(m):
    if m.from_user.id not in ADMIN_IDS:
        return
    parts = m.text.split()
    if len(parts) < 2:
        bot.send_message(m.chat.id, "استفاده: /reset آیدی یا /reset all")
        return
    target = parts[1].lower()
    if target == "all":
        reset_all_memory()
        bot.send_message(m.chat.id, "✅ کل حافظه‌ی دیتابیس پاک شد.")
        return
    if target.isdigit():
        clear_history(int(target))
        bot.send_message(m.chat.id, f"✅ حافظه‌ی کاربر {target} پاک شد.")
    else:
        bot.send_message(m.chat.id, "ورودی نامعتبر.")


@bot.message_handler(commands=["translate"])
def cmd_translate(m):
    parts = m.text.split(None, 2)
    if len(parts) < 3:
        bot.send_message(m.chat.id, "استفاده: /translate زبان متن")
        return
    lang, text = parts[1], parts[2]
    msg = bot.send_message(m.chat.id, "⏳ در حال ترجمه...")
    answer = ask_ai(m.from_user.id, text, extra_task=f"Translate to {lang}. Only output the translation.")
    bot.edit_message_text(answer[:4000], m.chat.id, msg.message_id)


@bot.message_handler(commands=["summary"])
def cmd_summary(m):
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        bot.send_message(m.chat.id, "استفاده: /summary متن")
        return
    msg = bot.send_message(m.chat.id, "⏳ در حال خلاصه‌سازی...")
    answer = ask_ai(m.from_user.id, parts[1], extra_task="Summarize the following text in Persian concisely.")
    bot.edit_message_text(answer[:4000], m.chat.id, msg.message_id)


@bot.message_handler(commands=["image"])
def cmd_image(m):
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        bot.send_message(m.chat.id, "استفاده: /image توضیح عکس")
        return
    prompt = parts[1]
    msg = bot.send_message(m.chat.id, "🎨 در حال ساخت عکس...")

    def worker():
        img = generate_image(prompt)
        if img:
            try:
                bot.delete_message(m.chat.id, msg.message_id)
            except Exception:
                pass
            bot.send_photo(m.chat.id, img, caption=f"🖼 {prompt[:200]}")
        else:
            bot.edit_message_text("❌ نتونستم عکس بسازم.", m.chat.id, msg.message_id)

    threading.Thread(target=worker, daemon=True).start()


@bot.message_handler(commands=["voice"])
def cmd_voice(m):
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        bot.send_message(m.chat.id, "استفاده: /voice متن")
        return
    text = parts[1]
    lang = get_lang(m.from_user.id)
    msg = bot.send_message(m.chat.id, "🔊 در حال ساخت ویس...")

    def worker():
        audio = text_to_voice(text, lang=lang)
        if audio:
            try:
                bot.delete_message(m.chat.id, msg.message_id)
            except Exception:
                pass
            bot.send_voice(m.chat.id, audio)
        else:
            bot.edit_message_text("❌ نتونستم ویس بسازم (gTTS نصب نیست یا خطا داد).", m.chat.id, msg.message_id)

    threading.Thread(target=worker, daemon=True).start()


@bot.message_handler(commands=["ask"])
def cmd_ask(m):
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        return
    msg = bot.send_message(m.chat.id, "⏳ در حال فکر کردن...")
    answer = ask_ai(m.from_user.id, parts[1])
    bot.edit_message_text(answer[:4000], m.chat.id, msg.message_id)


@bot.message_handler(commands=["model"])
def cmd_model(m):
    global MODEL
    if m.from_user.id not in ADMIN_IDS:
        return
    parts = m.text.split(None, 1)
    if len(parts) < 2:
        bot.send_message(m.chat.id, f"مدل فعلی: <code>{MODEL}</code>
برای تغییر: /model نام_مدل")
        return
    MODEL = parts[1].strip()
    bot.send_message(m.chat.id, f"✅ مدل تغییر کرد به: <code>{MODEL}</code>")


@bot.callback_query_handler(func=lambda c: True)
def cb(call):
    data = call.data
    uid = call.from_user.id
    lang = get_lang(uid)
    t = TEXTS.get(lang, TEXTS["fa"])
[12/26/26 3:28 PM] 𝑀𝐴𝑀𝐴𝐷: if data == "inline_clear":
        clear_history(uid)
        bot.answer_callback_query(call.id, t["clear_done"])
    elif data == "inline_help":
        bot.answer_callback_query(call.id)
        bot.send_message(uid, t["help"])
    elif data == "inline_lang":
        bot.answer_callback_query(call.id)
        bot.send_message(uid, "🌐 زبان را انتخاب کن:", reply_markup=inline_lang_kb())
    elif data.startswith("setlang:"):
        new_lang = data.split(":")[1]
        set_lang(uid, new_lang)
        bot.answer_callback_query(call.id, "✅")
        bot.send_message(uid, f"✅ Language set to {new_lang}", reply_markup=main_kb(new_lang))


@bot.message_handler(content_types=["sticker", "animation"])
def handle_sticker(m):
    if not bot_enabled:
        return
    answer = ask_ai(m.from_user.id, "کاربر یک استیکر یا گیف فرستاد. با یک پیام کوتاه و دوستانه جواب بده.")
    bot.send_message(m.chat.id, answer)


@bot.message_handler(content_types=["photo", "voice"])
def handle_media(m):
    if not bot_enabled:
        return
    save_user(m.from_user)
    if m.photo:
        caption = m.caption or ""
        if caption:
            answer = ask_ai(m.from_user.id, f"کاربر عکس فرستاد با کپشن: {caption}. جواب مناسب بده.")
        else:
            answer = "عکس قشنگیه! ولی من فعلاً نمی‌تونم محتوای عکس رو ببینم."
    else:
        answer = "ویس شما رو دریافت کردم، ولی فعلاً قابلیت تبدیل ویس به متن ندارم."
    bot.send_message(m.chat.id, answer)


@bot.message_handler(func=lambda m: m.text and not m.text.startswith("/"))
def handle_text(m):
    if not bot_enabled:
        save_pending(m.from_user.id, m.chat.id, m.text)
        return
    now = time.time()
    last = user_last_ask.get(m.from_user.id, 0)
    if now - last < USER_COOLDOWN:
        bot.send_message(m.chat.id, TEXTS.get(get_lang(m.from_user.id), TEXTS["fa"])["cooldown"])
        return
    user_last_ask[m.from_user.id] = now

    save_user(m.from_user)
    lang = get_lang(m.from_user.id)
    t = TEXTS.get(lang, TEXTS["fa"])

    try:
        bot.send_chat_action(m.chat.id, t["typing"])
    except Exception:
        pass

    msg = bot.send_message(m.chat.id, t["thinking"])

    def worker():
        answer = ask_ai(m.from_user.id, m.text)
        try:
            bot.edit_message_text(answer[:4000], m.chat.id, msg.message_id)
        except Exception:
            bot.send_message(m.chat.id, answer[:4000])

    threading.Thread(target=worker, daemon=True).start()


if name == "main":
    init_db()
    print("Mamad Dana (v3) is running...")
    bot.infinity_polling(timeout=30, none_stop=True)
