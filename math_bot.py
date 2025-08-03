
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import os
import random

TOKEN = os.getenv("TG_TOKEN")
if not TOKEN:
    raise ValueError("TG_TOKEN environment variable is not set.")

# بيانات المستخدمين
user_data = {}

questions = {
    "1": {"text": "3425\nما الرقم في منزلة المئات؟", "options": ["2", "4", "3"], "answer": "4", "level": 1},
    "2": {"text": "ما هو العدد الأكبر؟\n3295 أم 5329؟", "options": ["3295", "5329"], "answer": "5329", "level": 1},
    "3": {"text": "ما العدد الذي يحتوي على 3 في منزلة الآلاف؟", "options": ["3425", "2345", "4312"], "answer": "3425", "level": 1},
    "4": {"text": "إذا أضفنا 100 إلى 3245، فما الناتج؟", "options": ["3345", "3244", "3145"], "answer": "3345", "level": 2},
    "5": {"text": "كم عدد الأرقام في العدد 849؟", "options": ["2", "3", "4"], "answer": "3", "level": 2},
    "6": {"text": "ما هو ناتج 9999 - 1؟", "options": ["9998", "9997", "9990"], "answer": "9998", "level": 3}
}

praises = [
    "أنا فخور بك جدًا! 🌟",
    "أنت ذكي جدًا وهذا يميزك! 💡",
    "عمل رائع! تستحق جائزة كبيرة! 🎁",
    "كل يوم تتعلم فيه شيئًا جديدًا هو انتصار! 🎉",
    "موهبتك في الرياضيات تزداد كل يوم! 🌈"
]

motivational_story = (
    "✨ قصة قصيرة:\n"
    "كان هناك طفل يحب الأرقام لكنه كان يخاف من الخطأ.\n"
    "تعلم أن الأخطاء جزء من النجاح، وأصبح بطل الرياضيات في مدرسته!\n"
    "وأنت أيضاً يمكنك أن تكون بطلنا! 🌟"
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data[user_id] = {"score": 0, "mistakes": [], "mood": None, "level": 1, "stars": 0}

    await update.message.reply_text(
        "أهلاً بك يا نجمنا المحبوب! ❤️ هنا نساعدك تتعلم وتكبر بثقة وحب! 🌈"
    )

    keyboard = [
        [InlineKeyboardButton("ابدأ مغامرة الأرقام 🧠", callback_data="q_1")],
        [InlineKeyboardButton("كيف تشعر اليوم؟ 🌈", callback_data="mood_check")]
    ]
    await update.message.reply_text(
        "👋 اختر من الأسفل ما تريد فعله اليوم:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def send_question(query, qid):
    q = questions.get(qid)
    if not q:
        await query.message.reply_text("🎉 انتهت الأسئلة! أنت نجم الرياضيات ⭐")
        return

    user_id = query.from_user.id
    user_level = user_data[user_id]["level"]
    if q["level"] > user_level:
        await query.message.reply_text("🔒 هذا السؤال صعب قليلًا، سنفتحه لاحقًا عند تقدمك!")
        return

    buttons = [
        [InlineKeyboardButton(opt, callback_data=f"a_{qid}_{opt}")]
        for opt in q['options']
    ]
    await query.message.reply_text(
        q['text'],
        reply_markup=InlineKeyboardMarkup(buttons)
    )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    if data.startswith("q_"):
        qid = data.split("_")[1]
        await send_question(query, qid)

    elif data.startswith("a_"):
        _, qid, chosen = data.split("_")
        q = questions[qid]
        correct = q['answer']

        if chosen == correct:
            user_data[user_id]["score"] += 1
            user_data[user_id]["stars"] += 1

            praise_msg = random.choice(praises)
            await query.message.reply_text(
                f"✅ إجابة صحيحة! {praise_msg} ⭐ حصلت على نجمة! (المجموع: {user_data[user_id]['stars']})"
            )

            # بعد كل 3 إجابات صحيحة، رفع المستوى
            if user_data[user_id]["score"] % 3 == 0 and user_data[user_id]["level"] < 3:
                user_data[user_id]["level"] += 1
                await query.message.reply_text("🎉 تهانينا! تم فتح مستوى جديد! ✨")

            # بعد كل 5 نجوم، إرسال قصة تحفيزية
            if user_data[user_id]["stars"] % 5 == 0:
                await query.message.reply_text(motivational_story)

            next_qid = str(int(qid) + 1)
            await send_question(query, next_qid)
        else:
            user_data[user_id]["mistakes"].append(qid)
            await query.message.reply_text("❌ ليست صحيحة، جرب من جديد!")
            await send_question(query, qid)

    elif data == "mood_check":
        keyboard = [
            [InlineKeyboardButton("😊 سعيد", callback_data="mood_happy")],
            [InlineKeyboardButton("😐 عادي", callback_data="mood_neutral")],
            [InlineKeyboardButton("😔 حزين", callback_data="mood_sad")]
        ]
        await query.message.reply_text("كيف تشعر اليوم؟ اختر واحدة:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith("mood_"):
        mood = data.split("_")[1]
        user_data[user_id]["mood"] = mood
        mood_responses = {
            "happy": "🌞 رائع! يسعدني أنك سعيد! دعنا نبدأ التحدي!",
            "neutral": "🧘 لا بأس، سنحاول أن نجعل يومك ممتعًا!",
            "sad": "🤗 أنا هنا لأجعلك تشعر بتحسن! لنبدأ بلعبة خفيفة!"
        }
        await query.message.reply_text(mood_responses[mood])

async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = user_data.get(user_id, {})
    score = data.get("score", 0)
    mistakes = data.get("mistakes", [])
    mood = data.get("mood", "غير محدد")
    stars = data.get("stars", 0)
    level = data.get("level", 1)

    report_text = (
        f"📊 تقرير الأداء:\n\n"
        f"✅ إجابات صحيحة: {score}\n"
        f"❌ أخطاء: {', '.join(mistakes) if mistakes else 'لا يوجد'}\n"
        f"🌟 عدد النجوم: {stars}\n"
        f"🔓 المستوى الحالي: {level}\n"
        f"🌈 شعورك: {mood}"
    )
    await update.message.reply_text(report_text)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("report", report))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.run_polling()

if __name__ == '__main__':
    main()
