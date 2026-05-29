import json
import os
from pathlib import Path
from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing. Put it in .env file.")

DATA = json.loads(Path("data.json").read_text(encoding="utf-8"))
SERVICES = DATA["services"]
WEBSITE_URL = DATA["website_url"]

MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["🚗 በብዛት የሚፈለጉ አገልግሎቶች"],
        ["📍 ቅርንጫፎች", "⏰ የስራ ሰዓት"],
        ["🌐 ድረ-ገጽ", "📘 ማኑዋል"],
    ],
    resize_keyboard=True
)

POPULAR_MENU = ReplyKeyboardMarkup(
    [[s["button"]] for s in SERVICES] + [["⬅️ ወደ ዋና ምናሌ"]],
    resize_keyboard=True
)

def service_message(service):
    docs = "\n".join([f"{i+1}. {doc}" for i, doc in enumerate(service["docs"])])
    return (
        f"🚗 {service['title']}\n\n"
        f"ዝርዝር:\n{service['summary']}\n\n"
        f"መስፈርቶች:\n{docs}\n\n"
        f"ተጨማሪ መረጃ:\n{WEBSITE_URL}"
    )

def find_service(text):
    q = text.strip().lower()
    for s in SERVICES:
        if text == s["button"]:
            return s
    aliases = {
        "ቦሎ": "bolo",
        "ሊብሬ": "libre_copy",
        "libre": "libre_copy",
        "ሠሌዳ": "lost_plate_libre",
        "ሰሌዳ": "lost_plate_libre",
        "ዝውውር": "transfer_sale",
        "ሽያጭ": "transfer_sale",
        "አዲስ": "new_registration",
        "ምዝገባ": "new_registration",
        "እገዳ": "restriction_release",
    }
    for word, key in aliases.items():
        if word in q:
            return next((s for s in SERVICES if s["key"] == key), None)
    for s in SERVICES:
        search = f"{s['title']} {s['summary']} {' '.join(s['docs'])}".lower()
        if q and q in search:
            return s
    return None

def branches_message():
    lines = ["📍 የቅርንጫፎች አድራሻ እና ካርታ\n"]
    for i, (name, address, link) in enumerate(DATA["branches"], start=1):
        lines.append(f"{i}. {name}\n{address}\n{link}\n")
    return "\n".join(lines)

def hours_message():
    return (
        "⏰ የስራ ሰዓት\n\n"
        "ቅርንጫፎች:\n" + DATA["working_hours"]["branches"] + "\n\n"
        "ማዕከል:\n" + DATA["working_hours"]["headquarters"]
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "እንኳን ወደ AADVLCAA የተሽከርካሪ አገልግሎት Bot በደህና መጡ።\n\nከታች ካሉት ምናሌዎች ይምረጡ።",
        reply_markup=MAIN_MENU
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""

    if text == "⬅️ ወደ ዋና ምናሌ":
        await update.message.reply_text("ዋና ምናሌ", reply_markup=MAIN_MENU)
        return

    if text == "🚗 በብዛት የሚፈለጉ አገልግሎቶች":
        await update.message.reply_text("የሚፈልጉትን አገልግሎት ይምረጡ።", reply_markup=POPULAR_MENU)
        return

    if text == "📍 ቅርንጫፎች":
        await update.message.reply_text(branches_message(), reply_markup=MAIN_MENU, disable_web_page_preview=True)
        return

    if text == "⏰ የስራ ሰዓት":
        await update.message.reply_text(hours_message(), reply_markup=MAIN_MENU)
        return

    if text == "🌐 ድረ-ገጽ":
        await update.message.reply_text(f"🌐 ድረ-ገጽ:\n{WEBSITE_URL}", reply_markup=MAIN_MENU)
        return

    if text == "📘 ማኑዋል":
        await update.message.reply_text(f"📘 ማኑዋል:\n{WEBSITE_URL}manuals.html", reply_markup=MAIN_MENU)
        return

    service = find_service(text)
    if service:
        await update.message.reply_text(service_message(service), reply_markup=MAIN_MENU, disable_web_page_preview=True)
        return

    await update.message.reply_text(
        "ይቅርታ፣ ጥያቄዎን አላገኘሁትም።\n\nለምሳሌ ይህን ይጻፉ፦ ቦሎ, ሊብሬ, ሠሌዳ, ዝውውር, እገዳ",
        reply_markup=MAIN_MENU
    )

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
