import os
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = os.getenv("BOT_TOKEN")

QUESTIONS = [
    {
        "question": "বাংলাদেশের রাজধানী কোনটি?",
        "options": ["ঢাকা", "চট্টগ্রাম", "খুলনা", "রাজশাহী"],
        "answer": 0,
    },
    {
        "question": "পৃথিবীর সবচেয়ে বড় মহাসাগর কোনটি?",
        "options": ["আটলান্টিক", "ভারত", "প্রশান্ত", "আর্কটিক"],
        "answer": 2,
    },
    {
        "question": "বাংলাদেশ কত সালে স্বাধীনতা লাভ করে?",
        "options": ["১৯৬৯", "১৯৭১", "১৯৭২", "১৯৭৫"],
        "answer": 1,
    },
    {
        "question": "সূর্যের সবচেয়ে কাছের গ্রহ কোনটি?",
        "options": ["পৃথিবী", "মঙ্গল", "বুধ", "শুক্র"],
        "answer": 2,
    },
    {
        "question": "৫ × ৬ = কত?",
        "options": ["২৫", "৩০", "৩৫", "৪০"],
        "answer": 1,
    },
]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎮 Quiz শুরু করুন", callback_data="start_quiz")]
    ]

    await update.message.reply_text(
        "🧠 *Welcome to Quiz Bot!*\n\n"
        "প্রতিটি সঠিক উত্তরের জন্য ১ পয়েন্ট পাবেন।\n"
        "Quiz শুরু করতে নিচের বাটনে চাপুন 👇",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data["score"] = 0
    context.user_data["question"] = 0

    # প্রশ্নগুলো random করা
    questions = QUESTIONS.copy()
    random.shuffle(questions)

    context.user_data["questions"] = questions

    await send_question(query, context)


async def send_question(query, context):
    questions = context.user_data["questions"]
    index = context.user_data["question"]

    if index >= len(questions):
        score = context.user_data["score"]

        keyboard = [
            [InlineKeyboardButton("🔄 আবার খেলুন", callback_data="start_quiz")]
        ]

        await query.edit_message_text(
            f"🏁 *Quiz শেষ!*\n\n"
            f"🎯 আপনার Score: *{score}/{len(questions)}*\n\n"
            f"ধন্যবাদ খেলার জন্য ❤️",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return

    q = questions[index]

    keyboard = []

    for i, option in enumerate(q["options"]):
        keyboard.append([
            InlineKeyboardButton(
                option,
                callback_data=f"answer_{i}"
            )
        ])

    await query.edit_message_text(
        f"🧠 *প্রশ্ন {index + 1}/{len(questions)}*\n\n"
        f"{q['question']}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    questions = context.user_data.get("questions")

    if not questions:
        return

    index = context.user_data.get("question", 0)
    score = context.user_data.get("score", 0)

    if index >= len(questions):
        return

    selected = int(query.data.split("_")[1])
    correct = questions[index]["answer"]

    if selected == correct:
        score += 1
        message = "✅ সঠিক উত্তর! +1 পয়েন্ট"
    else:
        message = (
            f"❌ ভুল উত্তর!\n"
            f"সঠিক উত্তর: {questions[index]['options'][correct]}"
        )

    context.user_data["score"] = score
    context.user_data["question"] = index + 1

    await query.edit_message_text(message)

    # পরের প্রশ্ন
    await query.message.reply_text("➡️ পরের প্রশ্ন আসছে...")

    await send_question(query, context)


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN পাওয়া যায়নি!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(start_quiz, pattern="^start_quiz$"))
    app.add_handler(CallbackQueryHandler(answer, pattern="^answer_"))

    print("🤖 Quiz Bot চালু হয়েছে...")

    app.run_polling()


if __name__ == "__main__":
    main()
