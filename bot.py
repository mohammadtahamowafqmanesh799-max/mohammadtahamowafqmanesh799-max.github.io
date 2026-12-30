import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from services.video import create_video

load_dotenv()
logging.basicConfig(level=logging.INFO)
TOKEN = __import__("os").getenv("TELEGRAM_BOT_TOKEN")

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎬 ساخت فیلم", callback_data="video"),
         InlineKeyboardButton("🖼 ساخت تصویر", callback_data="image")],
        [InlineKeyboardButton("📸 اینستاگرام", callback_data="instagram"),
         InlineKeyboardButton("✍️ کپشن و هشتگ", callback_data="caption")],
        [InlineKeyboardButton("ℹ️ راهنما", callback_data="help")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! به Mohammad Bot خوش آمدی.\nاز منوی زیر یک خدمت را انتخاب کن:",
        reply_markup=menu()
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "video":
        context.user_data["mode"] = "video"
        await q.message.reply_text("شرح فیلم موردنظرت را بفرست.")
    elif q.data == "caption":
        context.user_data["mode"] = "caption"
        await q.message.reply_text("موضوع پست یا ریلز را بفرست.")
    elif q.data == "image":
        await q.message.reply_text("بخش تولید تصویر هنوز به سرویس تصویر متصل نشده است.")
    elif q.data == "instagram":
        await q.message.reply_text("انتشار اینستاگرام پس از تنظیم دسترسی رسمی Meta فعال می‌شود.")
    else:
        await q.message.reply_text("برای شروع /start را بفرست.")

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    text = update.message.text or ""
    if mode == "video":
        await update.message.reply_text(await create_video(text))
    elif mode == "caption":
        await update.message.reply_text(
            f"پیشنهاد کپشن:\n{text}\n\n#هوش_مصنوعی #تولید_محتوا #اینستاگرام"
        )
    else:
        await update.message.reply_text("از منوی /start یک گزینه انتخاب کن.")

def main():
    if not TOKEN:
        raise RuntimeError("ابتدا TELEGRAM_BOT_TOKEN را در فایل .env تنظیم کنید.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, messages))
    app.run_polling()

if __name__ == "__main__":
    main()
