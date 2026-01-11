# Database/db_manager.py
import sqlite3
from datetime import datetime
import csv
import io


class DatabaseManager:
    """
    Класс для управления базой данных SQLite
    Содержит методы для создания таблиц, добавления задач, получения списка задач и экспорта в CSV
    """
    
    def __init__(self, db_path: str = "tasks.db"):
        """
        Инициализация соединения с базой данных
        
        Args:
            db_path (str): Путь к файлу базы данных
        """
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """
        Создание таблицы tasks при инициализации, если она не существует
        Таблица содержит: id (первичный ключ), text (текст задачи), user (имя пользователя), created_at (время создания), status, category
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Создаем таблицу tasks, если она не существует
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Проверяем, существуют ли колонки status и category, и добавляем их при необходимости
        cursor.execute("PRAGMA table_info(tasks)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'status' not in columns:
            cursor.execute("ALTER TABLE tasks ADD COLUMN status TEXT DEFAULT 'новая'")
        
        if 'category' not in columns:
            cursor.execute("ALTER TABLE tasks ADD COLUMN category TEXT DEFAULT 'без категории'")
        
        conn.commit()
        conn.close()
    
    def add_task(self, task_text: str, user_name: str):
        """
        Добавление новой задачи в базу данных
        
        Args:
            task_text (str): Текст задачи
            user_name (str): Имя пользователя, который добавил задачу
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Вставляем новую задачу в таблицу
        cursor.execute(
            "INSERT INTO tasks (text, user, status, category) VALUES (?, ?, ?, ?)",
            (task_text, user_name, 'новая', 'без категории')
        )
        
        conn.commit()
        conn.close()
    
    def get_all_tasks(self):
        """
        Получение всех задач из базы данных
        
        Returns:
            list: Список кортежей с информацией о задачах (id, text, user, created_at)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Выбираем все задачи из таблицы
        cursor.execute("SELECT id, text, user, created_at, status, category FROM tasks ORDER BY created_at DESC")
        tasks = cursor.fetchall()
        
        conn.close()
        return tasks
    
    def export_to_csv(self):
        """
        Экспорт всех задач в формат CSV
        
        Returns:
            io.StringIO: Объект StringIO с содержимым CSV-файла
        """
        # Получаем все задачи из базы данных
        tasks = self.get_all_tasks()
        
        # Создаем объект StringIO для хранения CSV-данных в памяти
        output = io.StringIO(newline='')
        writer = csv.writer(output, delimiter=',', quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
        
        # Записываем заголовки столбцов
        writer.writerow(['ID', 'Задача', 'Пользователь', 'Дата создания', 'Статус', 'Категория'])
        
        # Записываем данные задач
        for task in tasks:
            # Преобразуем дату в нужный формат
            from datetime import datetime
            dt = datetime.fromisoformat(task[3].replace('Z', '+00:00'))
            date_str = dt.strftime("%d.%m.%Y")
            time_str = dt.strftime("%H:%M")
            formatted_task = [task[0], task[1], task[2], f"{date_str} {time_str}", task[4], task[5]]
            writer.writerow(formatted_task)
        
        # Перемещаем указатель в начало файла
        output.seek(0)
        
        return output
    
    def delete_task_by_id(self, task_id: int):
        """
        Удаление задачи по ID
        
        Args:
            task_id (int): ID задачи для удаления
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Удаляем задачу по ID
        cursor.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )
        
        conn.commit()
        conn.close()