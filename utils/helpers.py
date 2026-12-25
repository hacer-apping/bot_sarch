from typing import List, Dict
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import RESULTS_PER_PAGE
from scrapers.parsers import clean_title, truncate_text


def format_results(query: str, results: List[Dict], page: int = 0) -> str:
    start_idx = page * RESULTS_PER_PAGE
    end_idx = start_idx + RESULTS_PER_PAGE
    page_results = results[start_idx:end_idx]

    if not page_results:
        return "😔 لم يتم العثور على نتائج"

    total_results = len(results)
    total_pages = (total_results + RESULTS_PER_PAGE - 1) // RESULTS_PER_PAGE

    msg = f"🎬 **نتائج البحث عن:** {truncate_text(query, 50)}\n"
    msg += f"📊 **{total_results} نتيجة** | صفحة {page + 1}/{total_pages}\n"
    msg += "─" * 30 + "\n\n"

    for i, result in enumerate(page_results, start_idx + 1):
        title = clean_title(result.get("title", "بدون عنوان"))
        url = result.get("url", "")
        source = result.get("source", "غير معروف")
        duration = result.get("duration", "")
        views = result.get("views", "")

        msg += f"**{i}.** {truncate_text(title, 60)}\n"
        msg += f"📍 {source}"

        if duration:
            msg += f" | ⏱️ {duration}"
        if views:
            msg += f" | 👁️ {views}"

        msg += "\n"
        msg += f"🔗 {url}\n\n"

    return msg


def create_pagination_keyboard(total_results: int, page: int = 0) -> InlineKeyboardMarkup:
    total_pages = (total_results + RESULTS_PER_PAGE - 1) // RESULTS_PER_PAGE

    buttons = []

    if page > 0:
        buttons.append(InlineKeyboardButton(
            "⬅️ السابق",
            callback_data=f"page_{page - 1}"
        ))

    buttons.append(InlineKeyboardButton(
        f"📄 {page + 1}/{total_pages}",
        callback_data="noop"
    ))

    if page < total_pages - 1:
        buttons.append(InlineKeyboardButton(
            "التالي ➡️",
            callback_data=f"page_{page + 1}"
        ))

    keyboard = [buttons]

    return InlineKeyboardMarkup(keyboard)
