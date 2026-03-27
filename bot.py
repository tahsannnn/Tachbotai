import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import yt_dlp
import requests

TOKEN = "8557489268:AAGJ1jg_VDBPN8Zdd813iqj7ByP1bRGpMi0"
ADMIN_ID = 7113067519  # তোমার Telegram ID

logging.basicConfig(level=logging.INFO)

# File DB
def load_users(file):
    if not os.path.exists(file):
        return []
    with open(file, "r") as f:
        return list(map(int, f.read().split()))

def save_user(user_id):
    users = load_users("users.txt")
    if user_id not in users:
        with open("users.txt", "a") as f:
            f.write(f"{user_id}\n")

def is_premium(user_id):
    return user_id in load_users("premium.txt")

# Start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    save_user(user_id)

    await update.message.reply_text(
        "🔥 TAHSAN'S TECH BOT 🔥\n\n"
        "📥 Send any link\n"
        "⚡ Choose format\n\n"
        "💎 Buy Premium for unlimited access"
    )

# Link receive
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    keyboard = [
        [InlineKeyboardButton("📹 Video", callback_data=f"video|{url}")],
        [InlineKeyboardButton("🎵 Audio", callback_data=f"audio|{url}")]
    ]
    await update.message.reply_text("Choose format:", reply_markup=InlineKeyboardMarkup(keyboard))

# Download
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data.split("|")
    mode = data[0]
    url = data[1]

    if not is_premium(user_id):
        await query.edit_message_text("⚠️ Free user!\n💎 Buy Premium (bKash/Nagad)")
        return

    await query.edit_message_text("⚡ Downloading...")

    try:
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best' if mode=="video" else 'bestaudio',
            'outtmpl': 'file.%(ext)s',
            'quiet': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        if mode == "video":
            await query.message.reply_video(open(filename, "rb"))
        else:
            await query.message.reply_audio(open(filename, "rb"))

        os.remove(filename)

    except:
        await query.message.reply_text("❌ Failed!")

# Admin commands
async def users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    total = len(load_users("users.txt"))
    await update.message.reply_text(f"👥 Total Users: {total}")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    msg = " ".join(context.args)
    for user in load_users("users.txt"):
        try:
            await context.bot.send_message(chat_id=user, text=msg)
        except:
            pass

# AI reply (simple)
async def ai_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if "hi" in text or "hello" in text:
        await update.message.reply_text("Hello! Send me a link 😎")

# Main
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("users", users))
    app.add_handler(CommandHandler("broadcast", broadcast))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.add_handler(MessageHandler(filters.TEXT, ai_reply))

    print("🚀 PRO BOT RUNNING")
    app.run_polling()

if __name__ == "__main__":
    main()
