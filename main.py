import os
import telebot
from telebot import types
from coffeeshop_db import create_orders_table, save_order, connect_db
from coffeeshop_db import create_feedback_table, save_feedback

TOKEN = os.getenv("TOKEN")
bot = telebot.TeleBot(TOKEN)

BUTTON_MENU = "📖 Меню"
BUTTON_FEEDBACK = "📝 Написать отзыв"
BUTTON_CONTACTS = "📞 Контакты"
BUTTON_CART = "🛒 Корзина"
BUTTON_HOURS = "🕒 Часы работы"
BUTTON_ADDRESSES = "📍 Адреса кофеен"

FEEDBACK_DATA = {}
orders = {}
create_orders_table()
create_feedback_table()
user_state = {}
user_carousel = {}

MENU = {
    "menu_coffee": [
        ("Эспрессо — 5.5 BYN", "espresso", "https://www.pngarts.com/files/1/Cafe-Espresso-Free-PNG-Image.png"),
        ("Американо — 8.0 BYN", "americano", "https://img.goodfon.com/original/3000x1961/1/46/kofe-chashka-zerna-blyudce-belyy.jpg"),
        ("Капучино — 7.0 BYN", "cappuccino", "https://www.pngarts.com/files/1/Cappuccino-PNG-Picture.png")
    ],
    "menu_pastry": [
        ("Круассан с малиной — 9.0 BYN", "raspberry_croissant", "https://img.magnific.com/premium-photo/raspberry-croissant-isolated-white-background_253984-6159.jpg"),
        ("Круассан с миндалем — 7.5 BYN", "almond_croissant", "https://images.heb.com/is/image/HEBGrocery/002023881-1?jpegSize=150&hei=1400&fit=constrain&qlt=75&v=1"),
        ("Улитка с яблоком и корицей — 5.0 BYN", "roll", "https://static.tildacdn.com/tild3163-3834-4830-b664-336664653133/uc.jpg")
    ],
    "menu_breakfast": [
        ("Сэндвич с яйцом пашот — 12.0 BYN", "sandwich", "https://www.angsarap.net/wp-content/uploads/2016/04/Open-Faced-Sandwich-of-Spicy-Pulled-Pork-and-Poached-Egg-Wide.jpg"),
        ("Сырники с клубникой и манговым муссом — 11.5 BYN", "cheesecakes", "https://i.ytimg.com/vi/JgrI0f6PHHk/maxresdefault.jpg"),
        ("Поке с лососем — 15.5 BYN", "poke", "https://images.getrecipekit.com/20250917202708-poke-20bowl-20recipe-20-36-20of-2041.jpg")
    ]
}

COFFEESHOPS = {
    "coffeeshop_one": {
        "address": "ул. Кофейная, 12, Минск",
        "login": "CoffeeCoffee",
        "password": "coffee1234",
    },
    "coffeeshop_two": {
        "address": "ул. Арабиковая, 7, Минск",
        "login": "ArabicaCoffee",
        "password": "arabica456",
    },
    "coffeeshop_three": {
        "address": "пр. Независимости, 85, Минск",
        "login": "IndependentCoffee",
        "password": "roast789",
    },
    "coffeeshop_four": {
        "address": "ул. Зерновая, 18, корпус 2, Минск",
        "login": "BeanCoffee",
        "password": "bean111",
    },
    "coffeeshop_five": {
        "address": "пр. Эспрессо, 9, кофейный квартал, Минск",
        "login": "EspressoCoffee",
        "password": "espresso222",
    }
}


def create_menu():
    keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.row(BUTTON_MENU, BUTTON_CART)
    keyboard.row(BUTTON_FEEDBACK, BUTTON_CONTACTS)
    keyboard.row(BUTTON_HOURS, BUTTON_ADDRESSES)

    return keyboard


def cancel_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("Отмена")
    return markup


def handle_soft_cancel(message):
    user_id = message.from_user.id

    if user_id in orders:
        items = orders[user_id].get("items", [])
        orders[user_id] = {"items": items}

    bot.send_message(
        message.chat.id,
        "Оформление отменено. Вы можете продолжить позже.",
        reply_markup=create_menu()
    )


def show_addresses(chat_id):
    inline_markup = types.InlineKeyboardMarkup(row_width=2)

    bot.send_photo(
        chat_id,
        photo='https://pub-ba1a74be17d7442a9f2541946eb9510e.r2.dev/shops/decf8801-936b-4a01-8f3a-72709604e6d7/0.jpg',
        caption="Как нас найти: \n\n"
                              "📍 ул. Кофейная, 12, Минск, 220000\n"
                              "📍 ул. Арабиковая, 7, Минск, 220020\n"
                              "📍 пр. Независимости, 85, Минск, 220005\n"
                              "📍 ул. Зерновая, 18, корпус 2, Минск, 220030\n"
                              "📍 пр. Эспрессо, 9, кофейный квартал, Минск, 220040",
        reply_markup=inline_markup
    )


def send_wifi(chat_id, key):
    shop = COFFEESHOPS.get(key)

    if not shop:
        bot.send_message(chat_id, "Кофейня не найдена")
        return

    text = (
        f"📍 Адрес: {shop['address']}\n\n"
        f"🛜 Wi-Fi:\n"
        f"Логин: `{shop['login']}`\n"
        f"Пароль: `{shop['password']}`"
    )

    bot.send_message(chat_id, text, parse_mode="Markdown")


def show_menu(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=1)
    categories = [
        ('☕️ Кофе', 'menu_coffee'),
        ('🥐 Выпечка', 'menu_pastry'),
        ('🍳 Завтраки', 'menu_breakfast')
    ]

    for text, callback in categories:
        markup.add(types.InlineKeyboardButton(text=text, callback_data=callback))

    bot.send_message(chat_id, 'Выберите категорию меню:', reply_markup=markup)


def show_category(chat_id, category):
    start_carousel(chat_id, category)


def show_hours(chat_id):
    bot.send_message(
        chat_id,
        "🕒 Часы работы:\n\n"
        "ПН–ПТ: 08:00–22:00\n"
        "СБ–ВС: 09:00–22:00"
    )


def show_contacts(chat_id):
    inline_markup = types.InlineKeyboardMarkup(row_width=2)

    google_button = types.InlineKeyboardButton(
        text='Google Maps',
        url='https://maps.app.goo.gl/sPAz961xHYza1FUA9'
    )

    yandex_button = types.InlineKeyboardButton(
        text='Yandex Maps',
        url='https://yandex.by/maps/-/CPS440oH'
    )

    inline_markup.add(google_button, yandex_button)

    bot.send_photo(
        chat_id,
        photo='https://s3-media0.fl.yelpcdn.com/bphoto/9x3cS06dQczaSGD13DHF8w/o.jpg',
        caption='📍 Адрес главного офиса: ул. Зыбицкая, 2 \n\n '
                '📞 Телефон: +375294578849 \n\n '
                '✉️ Почта: velvetlattecoffee@gmail.com',
        reply_markup=inline_markup
    )


def start_carousel(chat_id, category):
    user_carousel[chat_id] = {
        "category": category,
        "index": 0
    }
    send_carousel_item(chat_id)


def send_carousel_item(chat_id):
    state = user_carousel.get(chat_id)

    category = state["category"]
    index = state["index"]

    items = MENU.get(category, [])
    if not items:
        bot.send_message(chat_id, "Категория пуста.")
        return

    text, code, photo = items[index]
    markup = types.InlineKeyboardMarkup()
    buttons = []

    if index > 0:
        buttons.append(types.InlineKeyboardButton(" ← ", callback_data="car_prev"))

    buttons.append(types.InlineKeyboardButton("В корзину", callback_data=f"add_{code}"))

    if index < len(items) - 1:
        buttons.append(types.InlineKeyboardButton(" → ", callback_data="car_next"))

    markup.row(*buttons)

    bot.send_photo(
        chat_id,
        photo=photo,
        caption=text,
        reply_markup=markup
    )


def feedback(message):
    user_id = message.from_user.id

    if message.text == "Отмена":
        user_state.pop(user_id, None)
        bot.send_message(
            message.chat.id,
            "Отправка отзыва отменена.",
            reply_markup=create_menu()
        )
        return

    save_feedback(user_id, message.from_user.username, message.text)
    user_state.pop(user_id, None)
    bot.send_message(
        message.chat.id,
        "Ваш отзыв сохранён!",
        reply_markup=create_menu()
    )


def get_name(message):
    if message.text == "Отмена":
        handle_soft_cancel(message)
        return

    user_id = message.from_user.id

    if user_id not in orders:
        orders[user_id] = {}

    orders[user_id]["name"] = message.text

    msg = bot.send_message(
        message.chat.id,
        "Введите адрес доставки:",
        reply_markup=cancel_keyboard()
    )
    bot.register_next_step_handler(msg, get_address)


def get_address(message):
    if message.text == "Отмена":
        handle_soft_cancel(message)
        return

    user_id = message.from_user.id
    orders[user_id]["address"] = message.text
    msg = bot.send_message(
        message.chat.id,
        "Введите номер телефона:",
        reply_markup=cancel_keyboard()
    )
    bot.register_next_step_handler(msg, get_phone)


def get_phone(message):
    if message.text == "Отмена":
        handle_soft_cancel(message)
        return

    user_id = message.from_user.id
    orders[user_id]["phone"] = message.text
    data = orders[user_id]
    items = data.get("items", [])

    if not items:
        items_text = "Ваша корзина пуста."
    else:
        items_text = "\n".join(items)

    text = (
        f"📦 Подтвердите заказ:\n\n"
        f"• Имя: {data.get('name')}\n"
        f"• Адрес: {data.get('address')}\n"
        f"• Телефон: {data.get('phone')}\n\n"
        f"🛒 Заказ:\n{items_text}"
    )

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("Подтвердить", callback_data="confirm_order"),
        types.InlineKeyboardButton("Отменить", callback_data="cancel_order")
    )

    bot.send_message(message.chat.id, text, reply_markup=markup)


def handle_order_confirm(call):
    user_id = call.from_user.id
    data = orders.get(user_id)

    if not data:
        bot.send_message(call.message.chat.id, "Заказ не найден.")
        return

    items = data.get("items", [])
    items_text = ", ".join(items) if items else "Пусто."

    save_order(
        user_id,
        data['name'],
        data['address'],
        data['phone'],
        items_text
    )

    bot.send_message(call.message.chat.id, "Заказ оформлен! "
                                           "Оператор свяжется с вами ближайшие 10 минут для подтверждения заказа.")

    orders.pop(user_id, None)


def handle_order_cancel(call):
    user_id = call.from_user.id

    if user_id in orders:
        items = orders[user_id].get("items", [])
        orders[user_id] = {"items": items}

    bot.send_message(
        call.message.chat.id,
        "Оформление заказа отменено. Товары остались в корзине 🛒"
    )


@bot.message_handler(commands=['start'])
def start(message):
    with open('coffeeshop.png', 'rb') as photo:
        bot.send_photo(
            message.chat.id,
            photo=photo,
            caption=(
                'Привет! Я — Velvet Latte Bot ☕️\n\n'
                'Здесь вы можете быстро:\n\n'
                '• Посмотреть меню\n'
                '• Оформить заказ\n'
                '• Написать отзыв\n'
                '• Узнать контакты и часы работы\n\n'
                '✰ Чтобы оформить заказ, выберите товары из "Меню" и перейдите в "Корзину".\n\n'
                '✰ Чтобы увидеть полный список команд, воспользуйтесь /help.'
            ),
            reply_markup=create_menu()
        )


@bot.message_handler(commands=['help'])
def help_message(message):
    bot.send_message(
        message.chat.id,
        '💬 Список доступных команд:\n\n'
            '/menu – выбор категории меню\n'
            '/hours – часы работы\n'
            '/wifi – информация о Wi-Fi\n'
            '/bot – список команд\n'
            '/contacts – контакты\n'
            '/addresses – адреса наших кофеен\n'
            '/cart – показать товары в корзине\n'
            '/feedback – отправить отзыв, идею или предложение')


@bot.message_handler(commands=['bot'])
def bot_commands(message):
    bot.send_message(
        message.chat.id,
        'Выберите команду:',
        reply_markup=create_menu()
    )


@bot.message_handler(commands=['wifi'])
def wifi(message):
    markup = types.InlineKeyboardMarkup(row_width=1)

    markup.add(
        types.InlineKeyboardButton("ул. Кофейная", callback_data="wifi_coffeeshop_one"),
        types.InlineKeyboardButton("ул. Арабиковая", callback_data="wifi_coffeeshop_two"),
        types.InlineKeyboardButton("пр. Независимости", callback_data="wifi_coffeeshop_three"),
        types.InlineKeyboardButton("ул. Зерновая", callback_data="wifi_coffeeshop_four"),
        types.InlineKeyboardButton("пр. Эспрессо", callback_data="wifi_coffeeshop_five"),
    )

    bot.send_message(
        message.chat.id,
        "Выберите кофейню для просмотра Wi-Fi 🛜",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("wifi_"))
def wifi_callback(call):
    key = call.data.replace("wifi_", "")
    send_wifi(call.message.chat.id, key)
    bot.answer_callback_query(call.id)


@bot.callback_query_handler(func=lambda call: True)
def menu_handler(call):
    data = call.data

    if data.startswith("menu_"):
        show_category(call.message.chat.id, data)

    elif data.startswith("add_"):

        item_code = data.replace("add_", "")
        user_id = call.from_user.id
        item_name = None

        for category in MENU.values():
            for text, code, photo in category:
                if code == item_code:
                    item_name = text
                    break

        if not item_name:
            item_name = item_code

        if user_id not in orders:
            orders[user_id] = {"items": []}

        orders[user_id].setdefault("items", []).append(item_name)

        bot.send_message(call.message.chat.id, f"Добавлено в корзину: {item_name}")

    elif data == "back_menu":
        show_menu(call.message.chat.id)

    elif data == "confirm_order":
        handle_order_confirm(call)

    elif data == "cancel_order":
        handle_order_cancel(call)

    elif data == "car_next":
        chat_id = call.message.chat.id
        state = user_carousel.get(chat_id)
        if state and state["index"] < len(MENU[state["category"]]) - 1:
            state["index"] += 1
        bot.delete_message(chat_id, call.message.message_id)
        send_carousel_item(chat_id)

    elif data == "car_prev":
        chat_id = call.message.chat.id
        state = user_carousel.get(chat_id)
        if state and state["index"] > 0:
            state["index"] -= 1
        bot.delete_message(chat_id, call.message.message_id)
        send_carousel_item(chat_id)

    elif data == "go_order":
        user_id = call.from_user.id
        data_user = orders.get(user_id)

        if not data_user or not data_user.get("items"):
            bot.send_message(call.message.chat.id, "Ваша корзина пуста.")
            bot.answer_callback_query(call.id)
            return

        bot.send_message(call.message.chat.id, '💬 Переходим к оформлению заказа. \n'
                                               'В случае если вы передумали, нажмите на кнопку "Отмена" или введите в поле.')

        msg = bot.send_message(
            call.message.chat.id,
            "Введите ваше имя:",
            reply_markup=cancel_keyboard()
        )
        bot.register_next_step_handler(msg, get_name)

    elif data == "clear_cart":
        user_id = call.from_user.id

        if user_id in orders:
            orders[user_id]["items"] = []

        bot.send_message(call.message.chat.id, "Корзина очищена.")

    bot.answer_callback_query(call.id)


@bot.message_handler(commands=['feedback'])
def activation_feedback(msg):
    user_id = msg.from_user.id
    user_state[user_id] = "feedback"

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("Отмена")

    bot.send_message(
        msg.chat.id,
        "📬 Введите ваше сообщение для обратной связи, либо нажмите или введите «Отмена»:",
        reply_markup=markup
    )


@bot.message_handler(commands=['order'])
def start_order(message):
    msg = bot.send_message(message.chat.id, "Введите ваше имя:")
    bot.register_next_step_handler(msg, get_name)


@bot.message_handler(commands=['cart'])
def show_cart(message):
    user_id = message.from_user.id
    data = orders.get(user_id, {})

    items = data.get("items", [])

    if not items:
        bot.send_message(message.chat.id, "Ваша корзина пуста.")
        return

    text = "🛒 Ваша корзина:\n\n" + "\n".join(items)

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("Очистить корзину", callback_data="clear_cart"),
        types.InlineKeyboardButton("Оформить заказ", callback_data="go_order")
    )

    bot.send_message(message.chat.id, text, reply_markup=markup)


@bot.message_handler(commands=['menu'])
def menu_command(message):
    show_menu(message.chat.id)


@bot.message_handler(commands=['hours'])
def hours_command(message):
    show_hours(message.chat.id)


@bot.message_handler(commands=['contacts'])
def contact_command(message):
    show_contacts(message.chat.id)


@bot.message_handler(commands=['addresses'])
def address_command(message):
    show_addresses(message.chat.id)


@bot.message_handler(content_types=['text'])
def handle_buttons(message):
    text = message.text
    user_id = message.from_user.id

    if text == "Отмена":
        user_state.pop(user_id, None)
        bot.send_message(
            message.chat.id,
            "Действие отменено.",
            reply_markup=create_menu()
        )
        return

    if user_state.get(user_id) == "feedback":
        feedback(message)
        return

    if text == BUTTON_MENU:
        show_menu(message.chat.id)

    elif text == BUTTON_HOURS:
        show_hours(message.chat.id)

    elif text == BUTTON_CONTACTS:
        show_contacts(message.chat.id)

    elif text == BUTTON_CART:
        show_cart(message)

    elif text == BUTTON_FEEDBACK:
        activation_feedback(message)

    elif text == BUTTON_ADDRESSES:
        show_addresses(message.chat.id)

    else:
        bot.send_message(
            message.chat.id,
            "Бот вас не понял. Пожалуйста, используйте команды /start или /help, либо воспользуйтесь кнопками ниже 👇",
            reply_markup=create_menu()
        )


bot.infinity_polling()