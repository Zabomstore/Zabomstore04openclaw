import os
from groq import Groq
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]

client = Groq(api_key=GROQ_API_KEY)

historico = {}

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    mensagem = update.message.text

    if user_id not in historico:
        historico[user_id] = []

    historico[user_id].append({"role": "user", "content": mensagem})

    response = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[
            {"role": "system", "content": "Você é ZabomStore AI, uma assistente inteligente de atendimento ao cliente, simpática e prestativa."}
        ] + historico[user_id]
    )

    resposta = response.choices[0].message.content
    historico[user_id].append({"role": "assistant", "content": resposta})

    await update.message.reply_text(resposta)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Olá! Eu sou a ZabomStore AI, sua assistente de atendimento! Como posso te ajudar? 😊")

async def limpar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    historico.pop(user_id, None)
    await update.message.reply_text("🧹 Memória limpa! Podemos começar do zero.")

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("limpar", limpar))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

print("✅ ZabomStore AI Bot rodando...")
app.run_polling()
