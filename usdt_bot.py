import telebot
import requests
import time
from threading import Thread

bot = telebot.TeleBot('8342622745:AAEIuM7tl-QJjX8X-72EPKz-EyQNqxscG8U')

# Словарь для хранения подписок пользователей
subscribers = set()


def get_btc_price():
    url = 'https://api.binance.com/api/v3/ticker/price'
    try:
        response = requests.get(url, params={'symbol': 'BTCUSDT'})
        return float(response.json()['price'])
    except:
        return None


def price_alert_checker():
    last_price = None
    while True:
        current_price = get_btc_price()
        if current_price and last_price:
            change = ((current_price - last_price) / last_price) * 100

            # Если изменение больше 1%, отправляем уведомления
            if abs(change) > 1:
                for user_id in subscribers:
                    try:
                        direction = "📈" if change > 0 else "📉"
                        bot.send_message(
                            user_id,
                            f"{direction} Сильное движение BTC!\n"
                            f"Цена: ${current_price:,.2f}\n"
                            f"Изменение: {change:+.2f}%"
                        )
                    except:
                        pass

        last_price = current_price
        time.sleep(60)  # Проверяем каждую минуту


@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message,
                 "🚀 Привет! Я бот для отслеживания цены Bitcoin\n\n"
                 "Команды:\n"
                 "/price - текущая цена BTC\n"
                 "/subscribe - подписаться на уведомления\n"
                 "/unsubscribe - отписаться от уведомлений\n"
                 "/history - последние 10 цен"
                 )


@bot.message_handler(commands=['price'])
def send_price(message):
    price = get_btc_price()
    if price:
        bot.reply_to(message, f"💰 Текущая цена BTC: ${price:,.2f}")
    else:
        bot.reply_to(message, "❌ Ошибка получения цены")


@bot.message_handler(commands=['subscribe'])
def subscribe(message):
    subscribers.add(message.chat.id)
    bot.reply_to(message, "✅ Вы подписались на уведомления о сильных движениях цены!")


@bot.message_handler(commands=['unsubscribe'])
def unsubscribe(message):
    subscribers.discard(message.chat.id)
    bot.reply_to(message, "❌ Вы отписались от уведомлений")


@bot.message_handler(commands=['history'])
def send_history(message):
    prices = []
    for _ in range(10):
        price = get_btc_price()
        if price:
            prices.append(price)
        time.sleep(1)

    if prices:
        history_text = "📊 История цен BTC (последние 10 секунд):\n\n"
        for i, p in enumerate(prices, 1):
            history_text += f"{i}. ${p:,.2f}\n"

        history_text += f"\n📈 Максимум: ${max(prices):,.2f}"
        history_text += f"\n📉 Минимум: ${min(prices):,.2f}"
        history_text += f"\n📊 Среднее: ${sum(prices) / len(prices):,.2f}"

        bot.reply_to(message, history_text)


# Запускаем проверку цен в фоне
alert_thread = Thread(target=price_alert_checker, daemon=True)
alert_thread.start()

bot.polling()