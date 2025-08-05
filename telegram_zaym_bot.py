
import telebot
from telebot import types
import json
import datetime

TOKEN = "7991613591:AAEPPvUAptOYM_QnJLuEpgg8e813a-nEMqk"
OWNER_ID = 1372519766

bot = telebot.TeleBot(TOKEN)
user_data = {}

@bot.message_handler(commands=['start'])
def start(msg):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("💸 Взять в долг")
    bot.send_message(msg.chat.id, "Привет! Хочешь занять деньги? Нажми кнопку ниже.", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "💸 Взять в долг")
def ask_amount(msg):
    user_data[msg.chat.id] = {}
    bot.send_message(msg.chat.id, "Введите сумму займа (в рублях):")
    bot.register_next_step_handler(msg, ask_days)

def ask_days(msg):
    user_data[msg.chat.id]['amount'] = msg.text
    bot.send_message(msg.chat.id, "На сколько дней вы хотите взять деньги?")
    bot.register_next_step_handler(msg, ask_comment)

def ask_comment(msg):
    user_data[msg.chat.id]['days'] = msg.text
    bot.send_message(msg.chat.id, "Введите комментарий (на что нужен займ):")
    bot.register_next_step_handler(msg, finish_request)

def finish_request(msg):
    comment = msg.text
    data = user_data[msg.chat.id]
    data['comment'] = comment
    data['user_id'] = msg.chat.id
    data['username'] = msg.from_user.username or "Нет username"
    data['request_date'] = str(datetime.date.today())
    data['return_date'] = str(datetime.date.today() + datetime.timedelta(days=int(data['days'])))

    text = (
        f"📥 Новая заявка на займ\n"
        f"👤 @{data['username']} ({data['user_id']})\n"
        f"💰 Сумма: {data['amount']} ₽\n"
        f"📅 Срок: {data['days']} дней (до {data['return_date']})\n"
        f"📝 Комментарий: {data['comment']}"
    )

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Одобрить", callback_data=f"approve_{data['user_id']}"),
        types.InlineKeyboardButton("❌ Отказать", callback_data=f"reject_{data['user_id']}")
    )

    bot.send_message(OWNER_ID, text, reply_markup=markup)
    bot.send_message(msg.chat.id, "✅ Заявка отправлена. Ожидайте решения.")
    save_log(data)

def save_log(data):
    try:
        with open("debt_log.json", "r") as f:
            logs = json.load(f)
    except:
        logs = []
    logs.append(data)
    with open("debt_log.json", "w") as f:
        json.dump(logs, f, indent=2)

@bot.callback_query_handler(func=lambda call: True)
def handle_decision(call):
    if call.data.startswith("approve_"):
        user_id = int(call.data.split("_")[1])
        bot.send_message(user_id, "🎉 Ваша заявка на займ одобрена!")
        bot.answer_callback_query(call.id, "Заявка одобрена")
    elif call.data.startswith("reject_"):
        user_id = int(call.data.split("_")[1])
        bot.send_message(user_id, "❌ Ваша заявка на займ отклонена.")
        bot.answer_callback_query(call.id, "Заявка отклонена")

bot.polling()
