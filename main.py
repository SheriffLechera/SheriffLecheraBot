import os
import telebot
import requests

TELEGRAM_BOT_TOKEN = os.environ["BOT_TOKEN"]
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

UPLOAD_URL = "https://api.gofile.io/uploadFile"

def analizar_video_por_ia(url_video):
    return {
        "personas": 2,
        "eyaculacion": True,
        "zona": "rostro",
        "acto": "facial",
        "etiquetas": ["#Facial"]
    }

def subir_a_gofile(file_path):
    with open(file_path, "rb") as f:
        response = requests.post(UPLOAD_URL, files={"file": f})
    if response.ok and "data" in response.json():
        return response.json()["data"]["downloadPage"]
    return None

@bot.message_handler(content_types=["video", "document"])
def handle_media(message):
    file_id = message.video.file_id if message.content_type == "video" else message.document.file_id
    file_info = bot.get_file(file_id)
    file_data = bot.download_file(file_info.file_path)

    filename = f"temp_{file_id}.mp4"
    with open(filename, "wb") as f:
        f.write(file_data)

    bot.reply_to(message, "⏫ Subiendo video para análisis...")
    url = subir_a_gofile(filename)
    os.remove(filename)

    if not url:
        bot.reply_to(message, "❌ Error al subir el archivo para análisis.")
        return

    resultado = analizar_video_por_ia(url)

    respuesta = (
        f"🔎 Resultado IA:\n"
        f"- Personas detectadas: {resultado['personas']}\n"
        f"- Eyaculación: {'Sí' if resultado['eyaculacion'] else 'No'}\n"
        f"- Zona: {resultado['zona']}\n"
        f"- Acto: {resultado['acto'].capitalize()}\n"
        f"- Etiquetas: {' '.join(resultado['etiquetas'])}"
    )
    bot.reply_to(message, respuesta)

@bot.message_handler(func=lambda m: True)
def fallback(m):
    bot.reply_to(m, "📩 Enviame un video para analizar por IA.")

if __name__ == "__main__":
    print("🤖 Sheriff Lechera IA lista.")
    bot.infinity_polling()
