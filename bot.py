import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import requests

# --- Keep-alive imports ---
from flask import Flask
from threading import Thread

# Enable logging (helps with debugging)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# Load environment variables from .env
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
SHAPESINC_API_KEY = os.getenv("SHAPESINC_API_KEY")

# --- Keep-alive web server ---
app_flask = Flask('')

@app_flask.route('/')
def home():
    return "✅ Marin Kitagawa Bot is Alive!"

def run():
    app_flask.run(host="0.0.0.0", port=8080, debug=True)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- Shapes.inc API call ---
def ask_shapes(message: str) -> str:
    url = "https://api.shapes.inc/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {SHAPESINC_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "shapesinc/marinkitagawa-nzwd",
        "messages": [{"role": "user", "content": message}]
    }

    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"❌ Error: {response.status_code} - {response.text}"

# --- Telegram bot handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey! I’m Marin Kitagawa 💖 Ask me anything!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    username = update.message.from_user.username or update.message.from_user.first_name
    reply = ask_shapes(f"User @{username} says: {user_message}")
    await update.message.reply_text(reply)

# --- Main bot function ---
def main():
    keep_alive()  # start Flask web server
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Marin Kitagawa bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
