import random
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8646334193:AAHj2PkWR932ZCLMcYJvCD92SXn9O6HrKHc"

users = {}

# ================== DICTIONARIES ==================
en_tj = {
"car":"мошин","book":"китоб","house":"хона","water":"об","food":"хӯрок",
"school":"мактаб","teacher":"муаллим","friend":"дӯст","city":"шаҳр",
"sun":"офтоб","dog":"саг","cat":"гурба","happy":"хурсанд",
"big":"калон","small":"хурд","new":"нав","old":"кӯҳна"
}

ru_tj = {
"машина":"мошин","книга":"китоб","дом":"хона","вода":"об","еда":"хӯрок",
"школа":"мактаб","друг":"дӯст","город":"шаҳр","собака":"саг",
"кошка":"гурба","солнце":"офтоб"
}

en_ru = {
"car":"машина","book":"книга","house":"дом","water":"вода","food":"еда",
"school":"школа","friend":"друг","sun":"солнце","dog":"собака"
}

# ================== START ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    users[chat_id] = {
        "state": "name",
        "correct": 0,
        "wrong": 0,
        "best": 0,
        "answer": None,
        "mode": None
    }

    await update.message.reply_text("👋 Салом!\nНоми худро навис:")

# ================== MAIN ==================
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    text = update.message.text

    if chat_id not in users:
        await start(update, context)
        return

    user = users[chat_id]
    state = user["state"]

    # ================= 🔙 BACK =================
    if text == "🔙 Бозгашт":
        user["state"] = "menu"

        keyboard = [
            ["🧠 Тест", "🧮 Калькулятор"],
            ["✖️ Ҷадвал"],
            ["🔙 Бозгашт"]
        ]

        await update.message.reply_text(
            "🏠 Меню:",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        return

    # ================= NAME =================
    if state == "name":
        user["name"] = text
        user["state"] = "menu"

        keyboard = [
            ["🧠 Тест", "🧮 Калькулятор"],
            ["✖️ Ҷадвал"],
            ["🔙 Бозгашт"]
        ]

        await update.message.reply_text(
            f"✨ Хуш омадед, {text}!",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        return

    # ================= MENU =================
    if text == "🧠 Тест":
        keyboard = [
            ["🇬🇧 EN → TJ", "🇷🇺 RU → TJ"],
            ["🇬🇧 EN → RU"],
            ["🔙 Бозгашт"]
        ]

        await update.message.reply_text(
            "📚 Интихоб кун:",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        return

    if text == "🧮 Калькулятор":
        user["state"] = "calc"
        await update.message.reply_text("🧮 Мисол навис (мисол: 5+3):")
        return

    if text == "✖️ Ҷадвал":
        user["state"] = "table"
        await update.message.reply_text("🔢 Рақам навис:")
        return

    # ================= MODE =================
    if text == "🇬🇧 EN → TJ":
        user["state"] = "quiz"
        user["mode"] = en_tj
        await send_question(update)
        return

    if text == "🇷🇺 RU → TJ":
        user["state"] = "quiz"
        user["mode"] = ru_tj
        await send_question(update)
        return

    if text == "🇬🇧 EN → RU":
        user["state"] = "quiz"
        user["mode"] = en_ru
        await send_question(update)
        return

    # ================= QUIZ =================
    if state == "quiz":
        correct = user["answer"]

        if text == correct:
            user["correct"] += 1
            await update.message.reply_text("✅ Дуруст!")
        else:
            user["wrong"] += 1
            await update.message.reply_text(f"❌ Хато! → {correct}")

        if user["correct"] > user["best"]:
            user["best"] = user["correct"]

        await send_question(update)
        return

    # ================= CALC =================
    if state == "calc":
        try:
            result = eval(text)
            await update.message.reply_text(f"🧮 Натиҷа: {result}")
        except:
            await update.message.reply_text("❌ Хато!")
        return

    # ================= TABLE =================
    if state == "table" and text.isdigit():
        n = int(text)
        result = ""

        for i in range(1, 11):
            result += f"{n} × {i} = {n*i}\n"

        await update.message.reply_text(result)
        return

# ================== QUESTION ==================
async def send_question(update):
    chat_id = update.effective_chat.id
    user = users[chat_id]

    data = user["mode"]

    word, correct = random.choice(list(data.items()))

    options = list(data.values())
    random.shuffle(options)

    options = options[:3] + [correct]
    random.shuffle(options)

    user["answer"] = correct

    keyboard = [[o] for o in options] + [["🔙 Бозгашт"]]

    await update.message.reply_text(
        f"❓ {word} = ?",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )

# ================== RUN ==================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()