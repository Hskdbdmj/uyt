
import os
import requests
import fitz  # PyMuPDF
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")

# قائمة الكتب (بدون روابط)
BOOKS = {
    "اللغة العربيه الجزء الاول": {"pages": 136},
    "اللغة العربيه الجزء الثاني": {"pages": 136},
    "الرياضيات": {"pages": 196},
    "الاجتماعيات": {"pages": 140},
    "علم الاحياء": {"pages": 92},
    "الكيمياء": {"pages": 96},
    "الفيزياء": {"pages": 88},
    "اللغة الانكليزية(للكراس)": {"pages": 127},
    "اللغة الانكليزيه(الملون)": {"pages": 120},
    "الحاسوب": {"pages": 144},
    "التربيه الاسلاميه": {"pages": 120},
}

# روابط مباشرة للتحميل الداخلي (مخفية عن المستخدم)
PDF_URLS = {
    "اللغة العربيه الجزء الاول": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20العربي%20الثاني%20المتوسط%20الجزء%20الاول.pdf",
    "اللغة العربيه الجزء الثاني": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20العربي%20الثاني%20المتوسط%20الجزء%20الثاني.pdf",
    "الرياضيات": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الرياضيات%20الثاني%20المتوسط.pdf",
    "الاجتماعيات": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الاجتماعيات%20الثاني%20المتوسط.pdf",
    "علم الاحياء": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الاحياء%20الثاني%20المتوسط.pdf",
    "الكيمياء": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الكيمياء%20الثاني%20المتوسط.pdf",
    "الفيزياء": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الفيزياء%20الثاني%20المتوسط.pdf",
    "اللغة الانكليزية(للكراس)": "https://bk2.shr4.com/books/bb2/2023-2024/كتاب%20الانكليزي%20النشاط%20الثاني%20المتوسط.pdf",
    "اللغة الانكليزيه(الملون)": "https://bk2.shr4.com/books/bb2/2023-2024/كتاب%20الانكليزي%20الطالب%20الثاني%20المتوسط.pdf",
    "الحاسوب": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الحاسوب%20الثاني%20المتوسط.pdf",
    "التربيه الاسلاميه": "https://bk2.shr4.com/books/bb2/2024-2025/كتاب%20الاسلامية%20الثاني%20المتوسط.pdf",
}

# بناء الأزرار (3 في كل صف)
def build_keyboard():
    buttons = [InlineKeyboardButton(name, callback_data=name) for name in BOOKS.keys()]
    keyboard = [buttons[i:i+3] for i in range(0, len(buttons), 3)]
    return InlineKeyboardMarkup(keyboard)

# أمر البداية
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_markup = build_keyboard()
    sent = await update.message.reply_text("📚 اختر المادة:", reply_markup=reply_markup)
    context.user_data["menu_message_id"] = sent.message_id

# التعامل مع الأزرار
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    subject = query.data
    context.user_data["subject"] = subject
    await query.edit_message_text(f"📖 اخترت: {subject}\n✍️ أرسل رقم الصفحة (Reply على هذه الرسالة):")

# التعامل مع الرسائل النصية
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    # إذا كتب "بوت" فقط
    if text == "بوت":
        return await start(update, context)

    # إذا مو رد على رسالة البوت → تجاهل
    if not update.message.reply_to_message:
        return

    # تحقق من الرد
    if "subject" in context.user_data and text.isdigit():
        subject = context.user_data["subject"]
        page = int(text)
        total_pages = BOOKS[subject]["pages"]
        pdf_url = PDF_URLS[subject]

        if 1 <= page <= total_pages:
            try:
                # تحميل PDF مؤقتاً
                r = requests.get(pdf_url)
                pdf_path = f"/tmp/{subject}.pdf"
                with open(pdf_path, "wb") as f:
                    f.write(r.content)

                # قص الصفحة وتحويلها لصورة
                doc = fitz.open(pdf_path)
                pix = doc[page-1].get_pixmap()
                image_path = f"/tmp/{subject}_p{page}.png"
                pix.save(image_path)

                # إرسال الصورة (بدون روابط)
                await update.message.reply_photo(
                    photo=open(image_path, "rb"),
                    caption=f"📖 {subject} - صفحة {page}\n📌 مطور: نهاد خالد 👑"
                )
                doc.close()
            except Exception as e:
                await update.message.reply_text(f"⚠️ حدث خطأ أثناء فتح الصفحة: {e}")
        else:
            await update.message.reply_text("⚠️ هذه الصفحة غير موجودة!")

# تشغيل البوت
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()
