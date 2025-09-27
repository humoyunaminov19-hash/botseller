import os
import logging
from flask import Flask, request, jsonify
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import asyncio

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Получаем токен из переменных окружения
BOT_TOKEN = os.environ.get('BOT_TOKEN')
RENDER_EXTERNAL_URL = os.environ.get('RENDER_EXTERNAL_URL')

# Проверяем наличие обязательных переменных
if not BOT_TOKEN:
    logger.error("BOT_TOKEN не установлен! Установите переменную окружения BOT_TOKEN")
    # Не прерываем выполнение, чтобы приложение могло запуститься для проверки здоровья

# Ваш Telegram ID для уведомлений
ADMIN_ID = int(os.environ.get('ADMIN_ID', '6210398352'))

# Баннерное сообщение
BANNER_MESSAGE = """
🎯 *ДОБРО ПОЖАЛОВАТЬ В БОТ-МАСТЕРСКУЮ!*

*Assalomu alaykum!* 👋 
Меня зовут Бахтиёр - я профессиональный разработчик Telegram ботов.

🤖 *Почему выбирают меня?*
• 3+ лет опыта в разработке ботов
• 50+ успешных проектов
• Поддержка 24/7
• Гарантия качества

*Работаю круглосуточно через облачный хостинг!* ⏰
"""

# Тексты на узбекском языке
TEXTS = {
    'welcome': "Ассалому алейкум! Мен Telegram ботлар яратиш буйича мутахассисман.",
    'services_title': "📊 *МЕНГА БУЙУРТА БЕРИШИНГИЗ МУМКИН БУЛГАН ХИЗМАТЛАР:*",
    'service_basic': """
🤖 *СОДДА БОТ* (500,000 сум)
➖➖➖➖➖➖➖➖➖➖
✅ *Функционал:*
• 5 та командагача
• Текстли жавоблар
• Содда клавиатура
• Маълумотларни сақлаш

⏱ *Муддат:* 3-4 иш куни
""",
    'service_standard': """
🤖 *СТАНДАРТ БОТ* (1,200,000 сум)
➖➖➖➖➖➖➖➖➖➖
✅ *Функционал:*
• 10 та командагача
• База билан ишлаш
• Файл юклаш
• Тўлов тизими
• Админ панели

⏱ *Муддат:* 5-7 иш куни
""",
    'service_premium': """
🤖 *ПРЕМИУМ БОТ* (2,500,000 сум)
➖➖➖➖➖➖➖➖➖➖
✅ *Функционал:*
• Чексиз командалар
• Маълумотлар базаси
• Тўлов системаси (Click, Payme)
• Веб-интерфейс
• API уланиш
• 1 ойлик кузатиб бориш

⏱ *Муддат:* 10-14 иш куни
""",
    'contact_info': """
📞 *АЛОКА УЧУН МАЪЛУМОТЛАР:*

👨‍💻 *Исм:* Бахтиёр
📱 *Телефон:* +998 90 123 45 67
📧 *Email:* botmaster@mail.uz
🌐 *Телеграм:* @bot_master

⏰ *Иш вақти:* 24/7 (круглосуточно)
""",
    'thanks_order': "✅ *Раҳмат! Сизнинг буюртмангиз қабул қилинди.*\n\nТез орода сиз билан боғланамиз.",
    'portfolio': "📁 *Менинг ишларим:*\n\nБу ерда менинг олдинги лойихаларимдан намуналар...",
    'auto_reply': "✅ *Хабарингиз қабул қилинди!*\n\nМен сизга тез орода жавоб бераман.",
    'bot_not_configured': "❌ Бот временно недоступен. Технические работы."
}

# Создаем Flask приложение
app = Flask(__name__)

# Глобальная переменная для бота
bot_app = None


def init_bot():
    """Инициализация бота только если токен доступен"""
    global bot_app

    if not BOT_TOKEN:
        logger.error("Не могу инициализировать бота: BOT_TOKEN не установлен")
        return False

    try:
        bot_app = Application.builder().token(BOT_TOKEN).build()

        # Добавляем обработчики
        bot_app.add_handler(CommandHandler("start", start))
        bot_app.add_handler(CallbackQueryHandler(button_handler))
        bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

        # Настраиваем вебхук если URL установлен
        if RENDER_EXTERNAL_URL:
            asyncio.get_event_loop().run_until_complete(set_webhook())

        logger.info("Бот успешно инициализирован")
        return True
    except Exception as e:
        logger.error(f"Ошибка инициализации бота: {e}")
        return False


async def set_webhook():
    """Установка вебхука"""
    try:
        webhook_url = f"{RENDER_EXTERNAL_URL}/webhook"
        await bot_app.bot.set_webhook(webhook_url)
        logger.info(f"Вебхук установлен: {webhook_url}")
    except Exception as e:
        logger.error(f"Ошибка установки вебхука: {e}")


# Обработчики команд бота
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not bot_app:
        await update.message.reply_text(TEXTS['bot_not_configured'])
        return

    await update.message.reply_text(BANNER_MESSAGE, parse_mode='Markdown')
    await show_services(update, context)


async def show_services(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [
        [InlineKeyboardButton("🤖 СОДДА БОТ - 500,000 сум", callback_data='service_basic')],
        [InlineKeyboardButton("🤖 СТАНДАРТ БОТ - 1,200,000 сум", callback_data='service_standard')],
        [InlineKeyboardButton("🤖 ПРЕМИУМ БОТ - 2,500,000 сум", callback_data='service_premium')],
        [InlineKeyboardButton("📞 Богланиш", callback_data='contact')],
        [InlineKeyboardButton("📁 Портфолио", callback_data='portfolio')],
        [InlineKeyboardButton("💼 Буюртма бериш", callback_data='order')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.edit_message_text(
            text=TEXTS['services_title'],
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            TEXTS['services_title'],
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == 'service_basic':
        await show_service_details(update, context, 'basic')
    elif data == 'service_standard':
        await show_service_details(update, context, 'standard')
    elif data == 'service_premium':
        await show_service_details(update, context, 'premium')
    elif data == 'contact':
        await show_contact(update, context)
    elif data == 'portfolio':
        await show_portfolio(update, context)
    elif data == 'order':
        await start_order(update, context)
    elif data == 'back_to_services':
        await show_services(update, context)


async def show_service_details(update: Update, context: ContextTypes.DEFAULT_TYPE, service_type: str):
    service_texts = {
        'basic': TEXTS['service_basic'],
        'standard': TEXTS['service_standard'],
        'premium': TEXTS['service_premium']
    }

    keyboard = [
        [InlineKeyboardButton("💼 Буюртма бериш", callback_data=f'order_{service_type}')],
        [InlineKeyboardButton("🔙 Ортга", callback_data='back_to_services')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.edit_message_text(
        text=service_texts[service_type],
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def show_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🔙 Ортга", callback_data='back_to_services')]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.edit_message_text(
        text=TEXTS['contact_info'],
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def show_portfolio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🔙 Ортга", callback_data='back_to_services')]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.edit_message_text(
        text=TEXTS['portfolio'],
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def start_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🤖 Содда бот", callback_data='order_basic')],
        [InlineKeyboardButton("🤖 Стандарт бот", callback_data='order_standard')],
        [InlineKeyboardButton("🤖 Премиум бот", callback_data='order_premium')],
        [InlineKeyboardButton("🔙 Ортга", callback_data='back_to_services')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.callback_query.edit_message_text(
        text="Қандай хизматни буюртмоқчисиз?",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not bot_app:
        await update.message.reply_text(TEXTS['bot_not_configured'])
        return

    await update.message.reply_text(TEXTS['auto_reply'], parse_mode='Markdown')
    await show_services(update, context)


# Flask маршруты
@app.route('/webhook', methods=['POST'])
def webhook():
    """Обработка вебхуков от Telegram"""
    if not bot_app:
        return jsonify({'status': 'error', 'message': 'Bot not initialized'}), 500

    try:
        update = Update.de_json(request.get_json(), bot_app.bot)
        asyncio.create_task(process_update(update))
        return jsonify({'status': 'ok'})
    except Exception as e:
        logger.error(f"Ошибка обработки вебхука: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


async def process_update(update):
    """Асинхронная обработка обновления"""
    try:
        await bot_app.process_update(update)
    except Exception as e:
        logger.error(f"Ошибка обработки обновления: {e}")


@app.route('/')
def home():
    return """
    <h1>🤖 Telegram Bot для продажи услуг</h1>
    <p>Бот активен и работает на Render!</p>
    <p>Для использования перейдите в Telegram:</p>
    <p><strong>Статус бота:</strong> {}</p>
    <p><a href="/health">Проверить здоровье приложения</a></p>
    """.format("✅ Активен" if bot_app else "❌ Не настроен")


@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'bot_configured': bool(bot_app),
        'token_set': bool(BOT_TOKEN),
        'webhook_url_set': bool(RENDER_EXTERNAL_URL)
    })


@app.route('/set_webhook')
def set_webhook_manual():
    """Ручная установка вебхука (для отладки)"""
    if not bot_app:
        return "Бот не инициализирован", 500

    try:
        asyncio.get_event_loop().run_until_complete(set_webhook())
        return "Вебхук установлен успешно"
    except Exception as e:
        return f"Ошибка: {e}", 500


# Инициализация при запуске
init_bot()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port, debug=False)