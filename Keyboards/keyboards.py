# Keyboards/keyboards.py
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard():
    """
    Создает клавиатуру с основными командами для удобного взаимодействия
    
    Returns:
        ReplyKeyboardMarkup: Объект клавиатуры с кнопками команд
    """
    # Создаем кнопки для основных команд
    keyboard = [
        [KeyboardButton(text="/start"), KeyboardButton(text="/add")],
        [KeyboardButton(text="/list"), KeyboardButton(text="/list_csv")]
    ]
    
    # Создаем разметку клавиатуры
    reply_markup = ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,  # Клавиатура будет подстраиваться под размер экрана
        one_time_keyboard=False  # Клавиатура не исчезнет после нажатия
    )
    
    return reply_markup