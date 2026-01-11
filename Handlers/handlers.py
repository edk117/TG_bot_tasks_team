# Handlers/handlers.py
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from Database.db_manager import DatabaseManager
from aiogram.types.input_file import BufferedInputFile
import io


router = Router()  # Создаем роутер для обработки сообщений


@router.message(Command("start"))
async def cmd_start(message: Message):
    """
    Обработчик команды /start
    Отправляет приветственное сообщение пользователю
    
    Args:
        message (Message): Объект сообщения от пользователя
    """
    user_name = message.from_user.first_name
    await message.answer(
        f"👋 Привет, {user_name}! Я бот для управления задачами в команде.\n\n"
        "Доступные команды:\n"
        "➕ /add - добавить задачу\n"
        "📋 /list - показать список задач\n"
        "📊 /list_csv - получить список задач в формате CSV\n"
        "❌ /del_task - удалить задачу по ID"
    )


@router.message(Command("add"))
async def cmd_add(message: Message):
    """
    Обработчик команды /add
    Запрашивает у пользователя текст задачи
    
    Args:
        message (Message): Объект сообщения от пользователя
    """
    global waiting_for_input
    user_id = message.from_user.id
    waiting_for_input[user_id] = "add"
    await message.answer("📝 Введите текст задачи:")


@router.message(Command("del_task"))
async def cmd_del_task(message: Message):
    """
    Обработчик команды /del_task
    Запрашивает у пользователя ID задачи для удаления
    
    Args:
        message (Message): Объект сообщения от пользователя
    """
    global waiting_for_input
    user_id = message.from_user.id
    waiting_for_input[user_id] = "delete"
    await message.answer("❌ Введите ID задачи для удаления:")


# Глобальная переменная для отслеживания режима ожидания ввода
waiting_for_input = {}


@router.message(F.text, lambda message: hasattr(message, 'text') and not message.text.startswith('/'))
async def process_task_text(message: Message, db: DatabaseManager):
    """
    Обработчик текстовых сообщений, которые не являются командами
    Может добавлять или удалять задачи в зависимости от контекста
    
    Args:
        message (Message): Объект сообщения от пользователя
        db (DatabaseManager): Объект для работы с базой данных
    """
    user_id = message.from_user.id
    
    if user_id in waiting_for_input:
        # Проверяем, что пользователь отвечает на наше сообщение
        mode = waiting_for_input[user_id]
        
        if mode == "add":
            # Это добавление задачи
            task_text = message.text
            user_name = message.from_user.full_name  # Получаем полное имя пользователя
            
            # Добавляем задачу в базу данных
            db.add_task(task_text, user_name)
            
            # Получаем все задачи для определения номера новой задачи
            all_tasks = db.get_all_tasks()
            new_task_number = len(all_tasks)
            
            # Подтверждаем добавление задачи
            await message.answer(f"✅ Задача #{new_task_number} успешно добавлена: {task_text}")
            
            # Удаляем пользователя из списка ожидания
            del waiting_for_input[user_id]
        elif mode == "delete":
            # Это удаление задачи
            try:
                task_id = int(message.text)
                user_name = message.from_user.full_name  # Получаем полное имя пользователя
                
                # Проверяем, существует ли задача с таким ID
                all_tasks = db.get_all_tasks()
                task_exists = any(task[0] == task_id for task in all_tasks)
                
                if task_exists:
                    # Удаляем задачу из базы данных
                    db.delete_task_by_id(task_id)
                    
                    # Подтверждаем удаление задачи
                    await message.answer(f'❌ Задача #{task_id} успешно удалена')
                else:
                    # Сообщаем, что задача не найдена
                    await message.answer(f'⚠️ Задача с ID #{task_id} не найдена в списке')
            except ValueError:
                # Если введённое значение не является числом
                await message.answer(f'⚠️ Неверный формат ID. Введите число.')
            
            # Удаляем пользователя из списка ожидания
            del waiting_for_input[user_id]
    else:
        # Если пользователь не в режиме ожидания, обрабатываем как добавление задачи
        task_text = message.text
        user_name = message.from_user.full_name  # Получаем полное имя пользователя
        
        # Добавляем задачу в базу данных
        db.add_task(task_text, user_name)
        
        # Получаем все задачи для определения номера новой задачи
        all_tasks = db.get_all_tasks()
        new_task_number = len(all_tasks)
        
        # Подтверждаем добавление задачи
        await message.answer(f"✅ Задача #{new_task_number} успешно добавлена: {task_text}")


@router.message(Command("list"))
async def cmd_list(message: Message, db: DatabaseManager):
    """
    Обработчик команды /list
    Отправляет пользователю список всех задач
    
    Args:
        message (Message): Объект сообщения от пользователя
        db (DatabaseManager): Объект для работы с базой данных
    """
    # Получаем все задачи из базы данных
    tasks = db.get_all_tasks()
    
    if not tasks:
        # Если задач нет, сообщаем об этом
        await message.answer("📋 Список задач пуст.")
        return
    
    # Формируем текст со списком задач
    tasks_text = "Список задач:\n\n"
    for task in tasks:
        # task - это кортеж (id, text, user, created_at)
        from datetime import datetime
        # Преобразуем строку даты в объект datetime
        dt = datetime.fromisoformat(task[3].replace('Z', '+00:00'))
        # Форматируем дату и время в нужный формат
        date_str = dt.strftime("%d.%m.%Y")
        time_str = dt.strftime("%H:%M")
        tasks_text += f"📋 Задача: {task[0]}\n📝 Текст задачи: {task[1]}\n👤 Автор: {task[2]}\n📊 Статус: {task[4]}\n🏷 Категория: {task[5]}\n📅 Дата создания: {date_str} {time_str}\n\n"
    
    # Отправляем список задач
    await message.answer(tasks_text)


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message, db: DatabaseManager):
    """
    Обработчик команды /list_csv
    Отправляет пользователю CSV-файл с задачами
    
    Args:
        message (Message): Объект сообщения от пользователя
        db (DatabaseManager): Объект для работы с базой данных
    """
    # Экспортируем задачи в CSV
    csv_data = db.export_to_csv()
    
    # Создаем документ для отправки
    csv_content = csv_data.getvalue()
    csv_bytes = csv_content.encode('utf-8-sig')  # Используем UTF-8 с BOM для корректного открытия в Excel
    document = BufferedInputFile(csv_bytes, filename="tasks.csv")
    
    # Отправляем CSV-файл пользователю
    await message.answer_document(document=document, caption="📊 Список задач в формате CSV")