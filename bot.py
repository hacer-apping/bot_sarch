import asyncio
import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from config import BOT_TOKEN, RESULTS_PER_PAGE
from search_engine import SearchEngine
from utils.helpers import format_results, create_pagination_keyboard

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

search_engine = SearchEngine()

WELCOME_MSG = """🔞 أهلاً بك في بوت البحث عن الفيديوهات!

أرسل اسم الفيديو أو وصف المحتوى
وسأبحث لك في مواقع +18 فقط

اضغط /help للمساعدة"""

HELP_MSG = """كيفية الاستخدام:

أرسل اسم الفيديو أو الوصف
ستحصل على نتائج من مواقع +18

أمثلة:
• اسم الممثل
• اسم الفيلم
• وصف المحتوى"""

ERROR_MSG = "حدث خطأ. حاول مرة أخرى"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME_MSG)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_MSG)


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args) if context.args else ""
    if not query:
        await update.message.reply_text("أدخل كلمة البحث")
        return
    await perform_search(update, context, query)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    query = update.message.text.strip()
    if not query:
        return
    await perform_search(update, context, query)


async def perform_search(update: Update, context: ContextTypes.DEFAULT_TYPE, query: str):
    status_msg = await update.message.reply_text(
        f"جاري البحث عن: {query}\nفي مواقع +18..."
    )

    try:
        results = await search_engine.search(query)

        if not results:
            await status_msg.edit_text(
                f"لم يتم العثور على نتائج لـ: {query}\nجرب كلمات مختلفة"
            )
            return

        context.user_data["last_results"] = results
        context.user_data["last_query"] = query

        keyboard = create_pagination_keyboard(len(results), page=0)
        result_text = format_results(query, results, page=0)

        await status_msg.edit_text(
            result_text,
            parse_mode="Markdown",
            reply_markup=keyboard,
            disable_web_page_preview=True
        )

    except Exception as e:
        logger.error(f"Search error: {e}")
        await status_msg.edit_text(ERROR_MSG)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "help":
        await query.edit_message_text(HELP_MSG)

    elif data.startswith("page_"):
        page = int(data.replace("page_", ""))
        results = context.user_data.get("last_results", [])
        search_query = context.user_data.get("last_query", "")

        if results:
            keyboard = create_pagination_keyboard(len(results), page)
            result_text = format_results(search_query, results, page=page)
            await query.edit_message_text(
                result_text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True
            )


async def run_bot():
    token = BOT_TOKEN
    logger.info(f"Token exists: {bool(token)}")
    logger.info(f"Token value: {token[:10]}..." if len(token) > 10 else "No token!")

    if not token or token == "PUT_YOUR_BOT_TOKEN_HERE":
        logger.error("BOT_TOKEN غير موجود! أضفه في Environment Variables على Render")
        return

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))

    logger.info("Starting bot polling...")

    async with application:
        await application.start()
        await application.updater.start_polling(
            drop_pending_updates=True,
            allowed_updates=Update.ALL_TYPES
        )
        logger.info("Bot is running! Waiting for messages...")
        while True:
            await asyncio.sleep(3600)
            logger.info("Bot still alive...")


if __name__ == "__main__":
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
