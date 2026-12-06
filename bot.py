
import os
import logging
from flask import Flask, request
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"]

app = Flask(__name__)

telegram_app = (
    Application.builder()
    .token(BOT_TOKEN)
    .build()
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello! Main tumhara Gemini AI Bot hoon. Kuch bhi poochho!"
    )


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from google import genai

    client = genai.Client(api_key=GEMINI_API_KEY)

    question = update.message.text

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question
        )

        answer = response.text or "Mujhe jawab nahi mila."
        await update.message.reply_text(answer)

    except Exception:
        logging.exception("Gemini request failed")
        await update.message.reply_text(
            "Abhi jawab nahi mil raha. Thodi der baad try karo."
        )


telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, chat)
)


@app.route("/", methods=["GET"])
def home():
    return "Gemini Telegram Bot is running!"


@app.route("/webhook", methods=["POST"])
async def webhook():
    data = request.get_json(force=True)
    update = Update.de_json(data, telegram_app.bot)
    await telegram_app.process_update(update)
    return "OK"


@app.route("/set-webhook", methods=["GET"])
async def set_webhook():
    await telegram_app.bot.set_webhook(
        url=f"{WEBHOOK_URL}/webhook"
    )
    return "Webhook set successfully!"


if __name__ == "__main__":
    import asyncio

    async def setup():
        await telegram_app.initialize()
        await telegram_app.start()

    asyncio.run(setup())

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
