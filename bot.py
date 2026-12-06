
import os
import requests
from flask import Flask, request
from google import genai

app = Flask(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"].rstrip("/")

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

gemini = genai.Client(api_key=GEMINI_API_KEY)


@app.route("/", methods=["GET"])
def home():
    return "Gemini Telegram Bot is running!"


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}
    message = data.get("message", {})

    chat = message.get("chat", {})
    chat_id = chat.get("id")
    question = message.get("text", "")

    if not chat_id or not question:
        return "OK", 200

    if question.startswith("/start"):
        answer = "Hello! Main Gemini AI Bot hoon. Mujhse kuch bhi poochho!"
    else:
        try:
            response = gemini.models.generate_content(
                model="gemini-2.5-flash",
                contents=question
            )
            answer = response.text or "Koi jawab nahi mila."
        except Exception:
            answer = "Sorry, abhi error aa raha hai. Dobara try karo."

    requests.post(
        f"{TELEGRAM_API}/sendMessage",
        json={"chat_id": chat_id, "text": answer},
        timeout=30
    )

    return "OK", 200


@app.route("/setup-webhook", methods=["GET"])
def setup_webhook():
    result = requests.post(
        f"{TELEGRAM_API}/setWebhook",
        json={"url": f"{WEBHOOK_URL}/webhook"},
        timeout=20
    )
    return result.text, result.status_code
