import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from datetime import datetime
import json

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ТВОЙ ТОКЕН
TOKEN = '8758213186:AAGWER-hUvka7sLCjsH4K8e6cDYkqse2ZiM'

# Структура питания по дням
MEAL_PLANS = {
    'понедельник': {
        '07:30': 'Чай с сахаром',
        '12:00': '5 вареных яиц + хлеб (2 куска) + свежий огурец',
        '15:00': 'Курица 250 г + гречка 100 г + огурцы/помидоры + рыбий жир',
        '17:30': '2 вареных яйца + хлеб (2 куска) + свежий огурец',
        '21:00': 'Омлет из 6 яиц + картофель 350 г + соленый огурец',
        '01:00': '2 вареных яйца + грецкие орехи 30 г'
    },
    'вторник': {
        '07:30': 'Чай с сахаром',
        '12:00': '5 яиц + хлеб (2 куска) + свежий огурец',
        '15:00': 'Курица 250 г + гречка 100 г + огурцы/помидоры + орехи + рыбий жир',
        '💤': 'Дневной сон',
        '21:00': 'Омлет из 6 яиц + картофель 300 г + огурцы/помидоры',
        '01:00': '2 яйца + грецкие орехи 30 г'
    },
    'среда': {
        '07:30': 'Чай с сахаром',
        '12:00': '5 яиц + хлеб (2 куска) + свежий огурец',
        '15:00': 'Курица 250 г + макароны 100 г + огурцы/помидоры + рыбий жир',
        '17:30': '2 яйца + хлеб (2 куска) + свежий огурец',
        '21:00': 'Омлет из 6 яиц + картофель 350 г + соленый огурец',
        '01:00': '2 яйца + грецкие орехи 30 г'
    },
    'четверг': {
        '07:30': 'Чай с сахаром',
        '12:00': '5 яиц + хлеб (2 куска) + свежий огурец',
        '15:00': 'Красная рыба 200 г + рис 100 г + огурцы/помидоры + орехи + рыбий жир',
        '💤': 'Дневной сон',
        '21:00': 'Омлет из 6 яиц + гречка 80 г + огурцы/помидоры',
        '01:00': '2 яйца + грецкие орехи 30 г'
    },
    'пятница': {
        '07:30': 'Чай с сахаром',
        '12:00': '5 яиц + хлеб (2 куска) + банан + свежий огурец',
        '15:00': 'Курица 250 г + гречка 100 г + огурцы/помидоры + рыбий жир',
        '17:30': '2 яйца + хлеб (2 куска) + свежий огурец + орехи 20 г',
        '21:00': 'Омлет из 6 яиц + картофель 400 г + соленый огурец',
        '01:00': '2 яйца + грецкие орехи 30 г'
    },
    'суббота': {
        '09:00': 'Чай с сахаром',
        '12:00': '5 яиц + хлеб (2 куска) + свежий огурец',
        '15:00': 'Курица 250 г + макароны 100 г + огурцы/помидоры + орехи + рыбий жир',
        '💤': 'Дневной сон',
        '21:00': 'Омлет из 6 яиц + гречка 80 г + огурцы/помидоры',
        '01:00': '2 яйца + грецкие орехи 30 г'
    },
    'воскресенье': {
        '09:00': 'Чай с сахаром',
        '12:00': '5 яиц + хлеб (2 куска) + свежий огурец',
        '15:00': 'Красная рыба 200 г + рис 100 г + огурцы/помидоры + рыбий жир',
        '18:00': '2 яйца + грецкие орехи 20 г + яблоко',
        '21:00': 'Омлет из 6 яиц + картофель 350 г + соленый огурец',
        '01:00': '2 яйца + грецкие орехи 30 г'
    }
}

# Планы тренировок по дням
WORKOUT_PLANS = {
    'понедельник': {
        'name': 'ГРУДЬ + БИЦЕПС',
        'exercises': [
            'Жим штанги лежа — 4×8-10',
            'Жим гантелей на наклонной скамье (30°) — 4×8-10',
            'Сведение рук в кроссовере — 3×12-15',
            'Подъем штанги на бицепс — 4×8-10',
            'Подъем гантелей на бицепс сидя — 3×10-12',
            'Молотки с гантелями — 3×10-12'
        ]
    },
    'вторник': {
        'name': 'ОТДЫХ',
        'exercises': []
    },
    'среда': {
        'name': 'СПИНА + ТРИЦЕПС',
        'exercises': [
            'Подтягивания (или тяга верхнего блока) — 4×8-10',
            'Тяга штанги в наклоне — 4×8-10',
            'Тяга гантели одной рукой — 3×10-12',
            'Жим лежа узким хватом — 4×8-10',
            'Разгибание рук на блоке — 3×12-15',
            'Алмазные отжимания — 3×10-12'
        ]
    },
    'четверг': {
        'name': 'ОТДЫХ',
        'exercises': []
    },
    'пятница': {
        'name': 'НОГИ + ПЛЕЧИ',
        'exercises': [
            'Приседания со штангой — 4×8-10',
            'Жим ногами — 3×10-12',
            'Зашагивания на платформу — 3×10-12 (на каждую ногу)',
            'Жим в тренажере Смита — 4×8-10',
            'Разведение гантелей в стороны — 3×12-15',
            'Подъем на носки — 4×15-20'
        ]
    },
    'суббота': {
        'name': 'ОТДЫХ',
        'exercises': []
    },
    'воскресенье': {
        'name': 'ОТДЫХ',
        'exercises': []
    }
}

# Хранилище состояния пользователей
user_data = {}

def get_user_data(user_id: int, day: str):
    """Получить или создать данные пользователя для конкретного дня"""
    if user_id not in user_data:
        user_data[user_id] = {}
    
    # Определяем сегодняшний день, если не указан
    if not day:
        weekdays = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']
        today_index = datetime.now().weekday()
        day = weekdays[today_index]
    
    if day not in user_data[user_id]:
        # Инициализируем новый день
        user_data[user_id][day] = {
            'meals': {time: False for time in MEAL_PLANS.get(day, {}).keys()},
            'workouts': {ex: False for ex in WORKOUT_PLANS.get(day, {}).get('exercises', [])}
        }
    
    return user_data[user_id][day], day

def get_meal_keyboard(user_id: int, day: str):
    """Создать клавиатуру с приемами пищи"""
    data, _ = get_user_data(user_id, day)
    meals = MEAL_PLANS.get(day, {})
    
    keyboard = []
    for time, description in meals.items():
        # Проверяем, отмечен ли прием
        if data['meals'].get(time, False):
            text = f"✅ {time} — {description}"
        else:
            text = f"⭕ {time} — {description}"
        
        callback = f"meal_{day}_{time}"
        keyboard.append([InlineKeyboardButton(text, callback_data=callback)])
    
    return InlineKeyboardMarkup(keyboard)

def get_workout_keyboard(user_id: int, day: str):
    """Создать клавиатуру с упражнениями"""
    data, _ = get_user_data(user_id, day)
    workout = WORKOUT_PLANS.get(day, {})
    exercises = workout.get('exercises', [])
    
    if not exercises:
        return None
    
    keyboard = []
    for i, exercise in enumerate(exercises):
        # Проверяем, отмечено ли упражнение
        if data['workouts'].get(exercise, False):
            text = f"✅ {exercise}"
        else:
            text = f"⭕ {exercise}"
        
        callback = f"workout_{day}_{i}"
        keyboard.append([InlineKeyboardButton(text, callback_data=callback)])
    
    return InlineKeyboardMarkup(keyboard)

def get_reset_keyboard(day: str):
    """Кнопка сброса для дня"""
    keyboard = [[InlineKeyboardButton("🔄 Сбросить все отметки", callback_data=f"reset_{day}")]]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    
    # Определяем текущий день
    weekdays = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']
    today = weekdays[datetime.now().weekday()]
    
    welcome_text = (
        f"👋 Привет, {user.first_name}!\n\n"
        f"📅 Сегодня {today.capitalize()}\n\n"
        "Я помогу тебе следить за питанием и тренировками:\n"
        "• ✅ Отмечай съеденное — нажимай на кнопки\n"
        "• 🔄 Сбрасывай отметки в конце дня\n"
        "• 📋 Смотри план на любой день\n\n"
        "Используй кнопки ниже 👇"
    )
    
    # Клавиатура для выбора дня
    days_keyboard = [
        [InlineKeyboardButton("📅 Понедельник", callback_data="day_понедельник")],
        [InlineKeyboardButton("📅 Вторник", callback_data="day_вторник")],
        [InlineKeyboardButton("📅 Среда", callback_data="day_среда")],
        [InlineKeyboardButton("📅 Четверг", callback_data="day_четверг")],
        [InlineKeyboardButton("📅 Пятница", callback_data="day_пятница")],
        [InlineKeyboardButton("📅 Суббота", callback_data="day_суббота")],
        [InlineKeyboardButton("📅 Воскресенье", callback_data="day_воскресенье")],
        [InlineKeyboardButton("📆 Сегодня", callback_data=f"day_{today}")]
    ]
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=InlineKeyboardMarkup(days_keyboard)
    )

async def show_day(update: Update, context: ContextTypes.DEFAULT_TYPE, day: str):
    """Показать план на конкретный день"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data, _ = get_user_data(user_id, day)
    
    # Получаем план питания и тренировок
    meals = MEAL_PLANS.get(day, {})
    workout = WORKOUT_PLANS.get(day, {})
    
    # Заголовок
    if day in ['вторник', 'четверг', 'суббота']:
        sleep_info = " 🛌 (Сплю днем)"
    else:
        sleep_info = ""
    
    header = f"📅 {day.capitalize()}{sleep_info}\nСон: 01:30 – 08:00\n\n"
    
    # Питание
    meal_text = "🍽️ ПИТАНИЕ:\n"
    for time, desc in meals.items():
        if data['meals'].get(time, False):
            meal_text += f"✅ {time} — {desc}\n"
        else:
            meal_text += f"⭕ {time} — {desc}\n"
    
    # Тренировка
    workout_text = f"\n🏋️ ТРЕНИРОВКА ({workout.get('name', 'ОТДЫХ')}):\n"
    if workout.get('exercises'):
        for ex in workout['exercises']:
            if data['workouts'].get(ex, False):
                workout_text += f"✅ {ex}\n"
            else:
                workout_text += f"⭕ {ex}\n"
    else:
        workout_text += "🧘 Отдых (тренировки нет)\n"
    
    full_text = header + meal_text + workout_text
    
    # Отправляем сообщение с клавиатурами
    await query.edit_message_text(
        full_text,
        reply_markup=None
    )
    
    # Отправляем отдельные клавиатуры для отметок
    meal_keyboard = get_meal_keyboard(user_id, day)
    await context.bot.send_message(
        chat_id=user_id,
        text="✅ Отмечай съеденное:",
        reply_markup=meal_keyboard
    )
    
    workout_keyboard = get_workout_keyboard(user_id, day)
    if workout_keyboard:
        await context.bot.send_message(
            chat_id=user_id,
            text="💪 Отмечай выполненные упражнения:",
            reply_markup=workout_keyboard
        )
    
    reset_keyboard = get_reset_keyboard(day)
    await context.bot.send_message(
        chat_id=user_id,
        text="🔄 Сбросить отметки в конце дня:",
        reply_markup=reset_keyboard
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    callback_data = query.data
    
    # Обработка выбора дня
    if callback_data.startswith('day_'):
        day = callback_data[4:]
        await show_day(update, context, day)
        return
    
    # Обработка отметок о еде
    if callback_data.startswith('meal_'):
        parts = callback_data.split('_')
        day = parts[1]
        time = parts[2]
        
        data, _ = get_user_data(user_id, day)
        data['meals'][time] = not data['meals'].get(time, False)
        
        # Обновляем клавиатуру
        meal_keyboard = get_meal_keyboard(user_id, day)
        await query.edit_message_reply_markup(reply_markup=meal_keyboard)
        
        # Показываем статус
        status = "✅ Отмечено" if data['meals'][time] else "⭕ Отметка снята"
        await query.answer(f"{status}: {time}")
        return
    
    # Обработка отметок о тренировках
    if callback_data.startswith('workout_'):
        parts = callback_data.split('_')
        day = parts[1]
        ex_index = int(parts[2])
        
        data, _ = get_user_data(user_id, day)
        exercises = WORKOUT_PLANS.get(day, {}).get('exercises', [])
        
        if 0 <= ex_index < len(exercises):
            exercise = exercises[ex_index]
            data['workouts'][exercise] = not data['workouts'].get(exercise, False)
            
            # Обновляем клавиатуру
            workout_keyboard = get_workout_keyboard(user_id, day)
            if workout_keyboard:
                await query.edit_message_reply_markup(reply_markup=workout_keyboard)
            
            # Показываем статус
            status = "✅ Выполнено" if data['workouts'][exercise] else "⭕ Отметка снята"
            await query.answer(f"{status}: {exercise[:20]}...")
        return
    
    # Обработка сброса
    if callback_data.startswith('reset_'):
        day = callback_data[6:]
        
        # Сбрасываем отметки
        user_data[user_id][day] = {
            'meals': {time: False for time in MEAL_PLANS.get(day, {}).keys()},
            'workouts': {ex: False for ex in WORKOUT_PLANS.get(day, {}).get('exercises', [])}
        }
        
        await query.answer(f"Все отметки на {day} сброшены")
        
        # Отправляем обновленные клавиатуры
        meal_keyboard = get_meal_keyboard(user_id, day)
        await context.bot.send_message(
            chat_id=user_id,
            text=f"✅ Отметки для {day} сброшены. Можно начинать заново:",
            reply_markup=meal_keyboard
        )
        
        workout_keyboard = get_workout_keyboard(user_id, day)
        if workout_keyboard:
            await context.bot.send_message(
                chat_id=user_id,
                text="💪 Упражнения:",
                reply_markup=workout_keyboard
            )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    help_text = (
        "📋 Как пользоваться ботом:\n\n"
        "1. Выбери день недели\n"
        "2. Отмечай съеденное — нажимай на кнопки с едой\n"
        "3. Отмечай выполненные упражнения — нажимай на кнопки с тренировкой\n"
        "4. В конце дня нажми 'Сбросить все отметки'\n\n"
        "✅ — прием отмечен / упражнение выполнено\n"
        "⭕ — еще не сделано\n\n"
        "Команды:\n"
        "/start — начать работу\n"
        "/help — эта справка"
    )
    await update.message.reply_text(help_text)

def main():
    """Запуск бота"""
    # Создаем приложение
    application = Application.builder().token(TOKEN).build()
    
    # Добавляем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Запускаем бота
    print("Бот запущен... Нажми Ctrl+C для остановки")
    application.run_polling()

if __name__ == '__main__':
    main()