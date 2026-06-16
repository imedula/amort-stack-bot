import telebot
from telebot import types
from datetime import datetime, timedelta
import json
import os

TOKEN = '8742421930:AAE9IQUG6zEEUnHi8RkBDvDmKbWsMSwBm3U'
YOUR_CHAT_ID = '6582391455'  # Твой ID для получения уведомлений

bot = telebot.TeleBot(TOKEN)

# Файл для хранения занятых слотов времени
DB_FILE = 'appointments.json'
user_data = {}

# Два фиксированных слота в день по 4 часа
ALL_HOURS = ["11:00", "15:00"]

# Функция для загрузки базы данных
def load_appointments():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

# Функция для сохранения брони
def save_appointment(date_str, time_str, chat_id):
    data = load_appointments()
    if date_str not in data:
        data[date_str] = {}
    
    # Сохраняем слот, привязывая его к chat_id клиента
    data[date_str][time_str] = str(chat_id)
    
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# Функция проверки: есть ли у пользователя активная запись?
def has_active_booking(chat_id):
    data = load_appointments()
    for date_str, slots in data.items():
        for time_str, b_chat_id in slots.items():
            if str(b_chat_id) == str(chat_id):
                return date_str, time_str
    return None

# Функция удаления записи (отмена)
def delete_appointment(chat_id):
    data = load_appointments()
    for date_str, slots in data.items():
        for time_str, b_chat_id in slots.items():
            if str(b_chat_id) == str(chat_id):
                del data[date_str][time_str]
                # Если в этот день больше нет записей, удаляем сам день
                if not data[date_str]:
                    del data[date_str]
                with open(DB_FILE, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)
                return date_str, time_str
    return None

# Умное главное меню
def main_menu(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("🛠 მომსახურება")
    btn2 = types.KeyboardButton("📍 მისამართი / კონტაქტები")
    markup.add(btn1, btn2)
    
    booking = has_active_booking(chat_id)
    if booking:
        btn3 = types.KeyboardButton("❌ ჯავშნის გაუქმება (Отменить запись)")
        markup.add(btn3)
    else:
        btn3 = types.KeyboardButton("📅 ჩაწერა დიაგნოსტიკაზე/რემონტზე")
        markup.add(btn3)
        
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    welcome = (
        f"მოგესალმებით Amord Stack-ში! 🚗💨\n\n"
        f"ჩვენ სპეციალიზებული ვართ ავტომობილის ამორტიზატორების პროფესიონალურ აღდგენაზე, "
        f"შეკეთებასა და აზოტით მაღალი წნევით გამართვაზე.\n\n"
        f"რით შემიძლია დაგეხმაროთ?"
    )
    bot.send_message(message.chat.id, welcome, reply_markup=main_menu(message.chat.id))

@bot.message_handler(content_types=['text'])
def handle_text(message):
    chat_id = message.chat.id
    
    if message.text == "🛠 მომსახურება":
        services = (
            "<b>ჩვენი მომსახურებები:</b>\n\n"
            "• ამორტიზატორების და სტოიკების აღდგენა/რემონტი\n"
            "• აზოტით გამართვა (მაღალი წნევა)\n"
            "• დაკიდების სისტემის (პერედოკის) ტიუნინგი და სიხისტის შეცვლა\n"
            "• სავალი ნაწილის კომპლექსური დიაგნოსტიკა\n\n"
            "<i>*ზუსტი ღირებულება განისაზღვრება ინდივიდუალურად.</i>"
        )
        bot.send_message(chat_id, services, parse_mode='html', reply_markup=main_menu(chat_id))
        
    elif message.text == "📍 მისამართი / კონტაქტები":
        contacts = (
            "<b>ავტოსერვისი Amord Stack:</b>\n\n"
            "📍 <b>მისამართი:</b> რუსთავი (ფიროსმანის 33)\n"
            "⏰ <b>სამუშაო საათები:</b> ორშ-შაბ 11:00-დან 19:00-მდე\n"
            "📞 <b>ტელეფონი:</b> +995 77 73 3 77\n\n"
            "გვესტუმრეთ, მუდამ კავშირზე ვართ!"
        )
        inline_markup = types.InlineKeyboardMarkup()
        maps_url = "https://maps.apple/p/hY630-gIWXqWJY" 
        btn_map = types.InlineKeyboardButton(text="📍 გახსენით რუკა (Открыть карту)", url=maps_url)
        inline_markup.add(btn_map)
        
        bot.send_message(chat_id, contacts, parse_mode='html', reply_markup=inline_markup)
        
    elif message.text == "📅 ჩაწერა დიაგნოსტიკაზე/რემონტზე":
        if has_active_booking(chat_id):
            bot.send_message(chat_id, "თქვენ უკვე გაქვთ აქტიური ჯავშანი! ახალი ჩაწერისთვის ჯერ გააუქმეთ ძველი.", reply_markup=main_menu(chat_id))
            return
            
        warning_msg = (
            "⚠️ <b>ყურადღება!</b>\n"
            "ეს ჯავშანი განკუთვნილია მხოლოდ <b>ამორტიზატორების და სავალი ნაწილის დიაგნოსტიკისთვის</b>. "
            "რემონტის დრო და ღირებულება განისაზღვრება დიაგნოსტიკის დასრულების შემდეგ.\n\n"
            "გთხოვთ დაწეროთ თქვენი ავტომობილის მარკა და მოდელი (მაგალითად: Toyota Camry):"
        )
        bot.send_message(chat_id, warning_msg, parse_mode='html')
        bot.register_next_step_handler(message, get_car_model)
        
    elif message.text == "❌ ჯავშნის გაუქმება (Отменить запись)":
        cancelled = delete_appointment(chat_id)
        if cancelled:
            date, time = cancelled
            bot.send_message(chat_id, "❌ თქვენი ჯავშანი წარმატებით გაუქმდა.", reply_markup=main_menu(chat_id))
            
            username = f"@{message.from_user.username}" if message.from_user.username else "Не указан"
            alert = (
                f"🚨 <b>ВНИМАНИЕ! КЛИЕНТ ОТМЕНИЛ ЗАПИСЬ!</b> 🚨\n\n"
                f"📅 <b>Было забронировано:</b> {date} в {time}\n"
                f"👤 <b>Кто отменил:</b> {username} (ID: {chat_id})\n\n"
                f"🔥 Слот снова СВОБОДЕН для записи!"
            )
            try:
                bot.send_message(YOUR_CHAT_ID, alert, parse_mode='html')
            except Exception as e:
                print(f"Ошибка отправки алерта об отмене: {e}")
        else:
            bot.send_message(chat_id, "აქტიური ჯავშანი არ მოიძებნა.", reply_markup=main_menu(chat_id))
            
    else:
        bot.send_message(chat_id, "გთხოვთ, აირჩიოთ სასურველი პუნქტი ქვედა მენიუდან 👇", reply_markup=main_menu(chat_id))

# ШАГ 1: Марка авто
def get_car_model(message):
    chat_id = message.chat.id
    user_data[chat_id] = {'car': message.text}
    bot.send_message(chat_id, "მოკლედ აღწერეთ პრობლემა (აკაკუნებს, ზეთი გასდის თუ აზოტის დამატება გსურთ):")
    bot.register_next_step_handler(message, get_problem)

# ШАГ 2: Описание проблемы 
def get_problem(message):
    chat_id = message.chat.id
    user_data[chat_id]['problem'] = message.text
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, row_width=2)
    btn_front = types.KeyboardButton("⬅️ წინა (Передний)")
    btn_rear = types.KeyboardButton("➡️ უკანა (Задний)")
    btn_all = types.KeyboardButton("🔄 კომპლექტი (Комплект)")
    markup.add(btn_front, btn_rear, btn_all)
    
    bot.send_message(chat_id, "რომელი ამორტიზატორი საჭიროებს შეკეთებას? 👇", reply_markup=markup)
    bot.register_next_step_handler(message, get_amort_type)

# ШАГ 2.5: Тип амортизатора -> Выбор даты
def get_amort_type(message):
    chat_id = message.chat.id
    user_data[chat_id]['amort_type'] = message.text
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, row_width=2)
    today = datetime.now()
    date_buttons = []
    
    for i in range(7):
        day = today + timedelta(days=i)
        if day.weekday() == 6:  # Пропускаем воскресенье
            continue
        status = "დღეს" if i == 0 else "ხვალ" if i == 1 else ""
        day_str = f"{day.strftime('%d.%m')}"
        if status:
            day_str += f" ({status})"
        date_buttons.append(types.KeyboardButton(day_str))
        
    markup.add(*date_buttons)
    bot.send_message(chat_id, "აირჩიეთ სასურველი თარიღი დიაგნოსტიკისთვის 👇:", reply_markup=markup)
    bot.register_next_step_handler(message, get_date)

# ШАГ 3: Выбор даты -> Свободные слоты
def get_date(message):
    chat_id = message.chat.id
    chosen_date = message.text
    
    # Извлекаем только дату (убираем приписку " (დღეს)" / " (ხვალ)")
    clean_date = chosen_date.split(" ")[0]
    user_data[chat_id]['date'] = clean_date
    
    appointments = load_appointments()
    booked_hours = list(appointments.get(clean_date, {}).keys())
    available_hours = [h for h in ALL_HOURS if h not in booked_hours]
    
    if not available_hours:
        bot.send_message(chat_id, "სამწუხაროდ, ამ დღეს ყველა საათი დაკავებულია. გთხოვთ აირჩიოთ სხვა თარიღი /start ბრძანებით.")
        return

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, row_width=2)
    time_buttons = [types.KeyboardButton(h) for h in available_hours]
    markup.add(*time_buttons)
    
    bot.send_message(chat_id, "აირჩიეთ თავისუფალი დრო დიაგნოსტიკისთვის 👇:", reply_markup=markup)
    bot.register_next_step_handler(message, get_time)

# ШАГ 4: Выбор времени -> Запрос контакта
def get_time(message):
    chat_id = message.chat.id
    chosen_time = message.text
    
    if chosen_time not in ALL_HOURS:
        bot.send_message(chat_id, "გთხოვთ, აირჩიოთ время из предложенных кнопок.", reply_markup=main_menu(chat_id))
        return

    user_data[chat_id]['time'] = chosen_time
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    btn_contact = types.KeyboardButton("📞 გაზიარება (Поделиться контактом)", request_contact=True)
    markup.add(btn_contact)
    
    bot.send_message(chat_id, "გააზიარეთ თქვენი ნომერი телефона, нажав на кнопку ниже 👇", reply_markup=markup)
    bot.register_next_step_handler(message, finish_booking)

# ШАГ 5: Финал - сохранение и уведомления
def finish_booking(message):
    chat_id = message.chat.id
    
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = message.text
        
    user_data[chat_id]['phone'] = phone
    
    data = user_data[chat_id]
    car = data['car']
    prob = data['problem']
    amort = data['amort_type']
    date = data['date']
    time = data['time']
    
    # Сохраняем запись в JSON
    save_appointment(date, time, chat_id)
    
    # Сообщение клиенту
    text = (
        f"✅ <b>ჯავშანი წარმატებით დასრულდა!</b>\n\n"
        f"🚗 <b>მანქანა:</b> {car}\n"
        f"🛠 <b>პრობლემა:</b> {prob}\n"
        f"🛞 <b>ამორტიზატორი:</b> {amort}\n"
        f"📅 <b>თარიღი/დრო:</b> {date} в {time}\n"
        f"📞 <b>ტელეფონი:</b> {phone}\n\n"
        f"გელოდებით რუსთავში (ფიროსმანის 33)!"
    )
    bot.send_message(chat_id, text, parse_mode='html', reply_markup=main_menu(chat_id))
    
    # Уведомление владельцу (тебе)
    username = f"@{message.from_user.username}" if message.from_user.username else "Нет ника"
    alert = (
        f"🎉 <b>НОВАЯ ЗАПИСЬ НА РЕМОНТ!</b> 🎉\n\n"
        f"📅 <b>Дата/Время:</b> {date} в {time}\n"
        f"🚗 <b>Авто:</b> {car}\n"
        f"🛞 <b>Тип:</b> {amort}\n"
        f"👤 <b>Клиент:</b> {username} (ID: {chat_id})\n"
        f"📞 <b>Телефон:</b> {phone}"
    )
    try:
        bot.send_message(YOUR_CHAT_ID, alert, parse_mode='html')
    except Exception as e:
        print(f"Ошибка отправки алерта: {e}")

bot.infinity_polling()