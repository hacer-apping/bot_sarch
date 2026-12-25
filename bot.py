import asyncio
import logging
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

WELCOME_MSG = """🔞 **أهلاً بك في بوت البحث عن الفيديوهات!**

🔍 أرسل اسم الفيديو أو وصف المحتوى
وسأبحث لك في مواقع +18 فقط

👇 اضغط /start للبدء"""

HELP_MSG = """📖 **كيفية الاستخدام:**

1️⃣ أرسل اسم الفيديو أو الوصف
2️⃣ ستحصل على نتائج من مواقع +18

**أمثلة:**
• اسم الممثل
• اسم الفيلم
• وصف المحتوى"""

ERROR_MSG = "❌ حدث خطأ. حاول مرة أخرى"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        WELCOME_MSG,
        parse_mode="Markdown"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_MSG, parse_mode="Markdown")


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args) if context.args else ""

    if not query:
        await update.message.reply_text(
            "⚠️ أدخل كلمة البحث\nمثال: `/search اسم الفيديو`",
            parse_mode="Markdown"
        )
        return

    await perform_search(update, context, query)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()
    if not query:
        return
    await perform_search(update, context, query)


async def perform_search(update: Update, context: ContextTypes.DEFAULT_TYPE, query: str):
    status_msg = await update.message.reply_text(
        f"🔍 جاري البحث عن: **{query}**\n⏳ في مواقع +18...",
        parse_mode="Markdown"
    )

    try:
        results = await search_engine.search(query)

        if not results:
            await status_msg.edit_text(
                f"😔 لم يتم العثور على نتائج لـ: **{query}**\n"
                f"جرب كلمات مختلفة",
                parse_mode="Markdown"
            )
            return

        context.user_data["last_results"] = results
        context.user_data["last_query"] = query
        context.user_data["current_page"] = 0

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
        await query.edit_message_text(HELP_MSG, parse_mode="Markdown")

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


def main():
    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))

    print("🤖 البوت يعمل الآن...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()