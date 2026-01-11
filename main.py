# main.py
# Точка входа в Telegram-бота для командной работы с задачами

import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from Database.db_manager import DatabaseManager
from Handlers.handlers import router
import os
from dotenv import load_dotenv
load_dotenv()


async def main():
    """
    Основная асинхронная функция запуска бота
    Инициализирует все компоненты и запускает процесс обработки сообщений
    """
    # Получаем токен бота из переменной окружения
    # ВАЖНО: перед запуском бота нужно установить переменную окружения BOT_TOKEN
    bot_token = os.getenv("BOT_TOKEN")
    
    if not bot_token:
        print("Ошибка: Не найден токен бота. Установите переменную окружения BOT_TOKEN")
        return
    
    # Создаем объект бота
    bot = Bot(token=bot_token)
    
    # Создаем хранилище состояний FSM (Finite State Machine)
    storage = MemoryStorage()
    
    # Создаем диспетчер для обработки сообщений
    dp = Dispatcher(storage=storage)
    
    # Создаем менеджер базы данных
    db = DatabaseManager()
    
    # Регистрируем роутер с обработчиками команд
    dp.include_router(router)
    
    # Передаем объект базы данных во все обработчики через мидлварь
    async def db_middleware(handler, event, data):
        db = DatabaseManager()
        data["db"] = db
        return await handler(event, data)
    
    router.message.middleware(db_middleware)
    
    print("Бот запущен. Для остановки нажмите Ctrl+C")
    
    # Запускаем пропуск накопившихся апдейтов и получение новых
    await dp.start_polling(bot)


if __name__ == "__main__":
    # Запускаем основную функцию
    asyncio.run(main())
