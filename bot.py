import os
import random
import string
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

LETTERS = string.ascii_lowercase
ALNUM = string.ascii_lowercase + string.digits


def make_name(length: int, style: str) -> str:
    chars = LETTERS if style == "letters" else ALNUM
    name = "".join(random.choice(chars) for _ in range(length))
    if style in ("dot", "underscore") and length >= 4 and random.random() < 0.45:
        i = random.randint(1, length - 2)
        name = name[:i] + ("." if style == "dot" else "_") + name[i + 1 :]
    return name


def generate(length: int, count: int, style: str):
    result = set()
    while len(result) < count:
        result.add(make_name(length, style))
    return sorted(result)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keys = [
        [
            InlineKeyboardButton("ثلاثي", callback_data="g:3"),
            InlineKeyboardButton("رباعي", callback_data="g:4"),
            InlineKeyboardButton("خماسي", callback_data="g:5"),
        ],
        [InlineKeyboardButton("طريقة الفحص", callback_data="help")],
    ]
    await update.message.reply_text(
        "🎯 بوت اقتراح يوزرات Instagram وTikTok\n\n"
        "استخدم:\n/gen 4 20 mix\n/check username\n\n"
        "الفحص هنا يدوي عبر روابط المنصات؛ لا يوجد تأكيد آلي للتوفر.",
        reply_markup=InlineKeyboardMarkup(keys),
    )


async def gen_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    try:
        length = int(args[0]) if len(args) > 0 else 4
        count = int(args[1]) if len(args) > 1 else 10
        style = args[2].lower() if len(args) > 2 else "mix"
        if length not in (3, 4, 5):
            raise ValueError("الطول 3 أو 4 أو 5.")
        if not 1 <= count <= 50:
            raise ValueError("العدد من 1 إلى 50.")
        if style not in ("letters", "mix", "dot", "underscore"):
            raise ValueError("النمط: letters أو mix أو dot أو underscore.")
    except (ValueError, IndexError) as exc:
        await update.message.reply_text(
            f"صيغة غير صحيحة: {exc}\nمثال: /gen 4 20 mix"
        )
        return

    names = generate(length, count, style)
    await update.message.reply_text(
        "🎯 اقتراحات اليوزرات:\n"
        + "\n".join("`" + name + "`" for name in names)
        + "\n\nلفحص اسم: /check username\nالتوليد لا يعني أن الاسم متاح.",
        parse_mode="Markdown",
    )


async def check_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("اكتب: /check username")
        return

    name = context.args[0].strip().lstrip("@")
    allowed = string.ascii_letters + string.digits + "._"
    if (
        len(name) > 30
        or not name
        or any(char not in allowed for char in name)
    ):
        await update.message.reply_text("الاسم غير صالح للفحص.")
        return

    keys = [
        [InlineKeyboardButton("فتح Instagram", url=f"https://www.instagram.com/{name}/")],
        [InlineKeyboardButton("فتح TikTok", url=f"https://www.tiktok.com/@{name}")],
    ]
    await update.message.reply_text(
        f"الاسم: @{name}\n"
        "افتح الروابط وتحقق من داخل المنصة. ظهور صفحة غير موجودة لا يثبت توفر الاسم؛ قد يكون محجوزاً.",
        reply_markup=InlineKeyboardMarkup(keys),
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data.startswith("g:"):
        length = int(query.data.split(":")[1])
        names = generate(length, 10, "mix")
        await query.message.reply_text(
            f"اقتراحات بطول {length}:\n"
            + "\n".join("`" + name + "`" for name in names)
            + "\nلفحص اسم: /check username",
            parse_mode="Markdown",
        )
    else:
        await query.message.reply_text(
            "أرسل /check username للحصول على روابط الحساب. "
            "التأكيد النهائي من داخل التطبيق."
        )


def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN غير مضبوط في Environment على Render.")

    # Render يحدد PORT تلقائياً. RENDER_EXTERNAL_URL يكون رابط الخدمة العام.
    port = int(os.environ.get("PORT", "10000"))
    base_url = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")
    if not base_url:
        raise RuntimeError("لم يتم العثور على RENDER_EXTERNAL_URL. تأكد أنك تشغّله كـ Web Service على Render.")

    webhook_path = os.environ.get("WEBHOOK_PATH", "telegram-webhook").strip("/")
    secret_token = os.environ.get("WEBHOOK_SECRET", "").strip() or None

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("gen", gen_cmd))
    application.add_handler(CommandHandler("check", check_cmd))
    application.add_handler(CallbackQueryHandler(buttons))

    application.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path=webhook_path,
        webhook_url=f"{base_url}/{webhook_path}",
        secret_token=secret_token,
        allowed_updates=Update.ALL_TYPES,
    )


if __name__ == "__main__":
    main()
