import os
import logging
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes


BOT_TOKEN = "8770692416:AAHOWLnagZM_gA2atcqb-92NeN4u3I2LMDE"


logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📚 Получить чек-лист", callback_data="get_checklist")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👩‍🏫 Привет! Я бот репетитора по русскому и английскому языку.\n\n"
        "📖 Нажми кнопку ниже, чтобы скачать бесплатный чек-лист\n"
        "«10 самых частых ошибок на ЦТ по русскому языку».",
        reply_markup=reply_markup
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "get_checklist":
        file_path = "checklist.pdf"
        if os.path.exists(file_path):
            with open(file_path, "rb") as pdf_file:
                await query.message.reply_document(
                    document=pdf_file,
                    caption="✅ Чек-лист готов! Сохраните и используйте.\n\n"
                            "📞 Если нужна помощь с предметами или подготовкой к экзаменам, пишите:\n"
                            "@Veronika_Vidibor88"
                )
        else:
            await query.message.reply_text(
                "❌ Файл временно недоступен. Пожалуйста, напишите @Veronika_Vidibor88, я отправлю вручную."
            )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Что умеет этот бот:\n"
        "• /start — приветствие и получение чек-листа\n"
        "• /help — эта справка\n"
        "• /about — информация об авторе\n\n"
        "Если бот не отвечает, нажмите /start."
    )


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 Автор бота — Вероника, репетитор по русскому и английскому языку.\n"
        "🎓 Подготовка к школе, помощь с домашними заданиями, ЦТ и экзамены.\n\n"
        "💬 Связаться: @Veronika_Vidibor88"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if text in ["привет", "здравствуйте", "hi", "hello"]:
        await update.message.reply_text("Привет! Нажми /start, чтобы получить чек-лист.")
    elif "гайд" in text or "чек-лист" in text:
        file_path = "checklist.pdf"
        if os.path.exists(file_path):
            with open(file_path, "rb") as pdf_file:
                await update.message.reply_document(document=pdf_file, caption="📄 Вот ваш чек-лист!")
        else:
            await update.message.reply_text("Файл временно недоступен. Напишите @Veronika_Vidibor88.")
    else:
        await update.message.reply_text(
            "Я не понимаю эту команду. Нажми /start, чтобы начать, или /help для списка команд."
        )


class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health' or self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Bot is running')
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
       
        pass

def run_http_server():
    """Запускает простой HTTP сервер на порту, который ожидает Render"""
    port = int(os.environ.get('PORT', 8080))
    server = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    logger.info(f"HTTP server started on port {port}")
    server.serve_forever()

def main():
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    
    http_thread = threading.Thread(target=run_http_server, daemon=True)
    http_thread.start()
    logger.info("HTTP server thread started")
    
   
    logger.info("Starting Telegram bot...")
    print("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
