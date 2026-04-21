import json
import os
import csv
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional


class Task:
    """
    Класс, представляющий одну задачу.

    Атрибуты:
        id (int): Уникальный идентификатор задачи
        title (str): Название задачи
        description (str): Описание задачи
        due_date (date): Дата выполнения
        priority (int): Приоритет (1-низкий, 2-средний, 3-высокий)
        category (str): Категория задачи (ЗАДАНИЕ 1)
        created_at (datetime): Дата создания задачи
        completed (bool): Выполнена ли задача
    """

    _next_id = 1

    def __init__(self, title: str, due_date: date, description: str = "", priority: int = 2, category: str = "Личное"):
        self.id = Task._next_id
        Task._next_id += 1

        self.title = title
        self.description = description
        self.due_date = due_date
        self.priority = priority
        self.category = category  # ЗАДАНИЕ 1: Добавлен атрибут category
        self.created_at = datetime.now()
        self.completed = False

    def days_until_due(self) -> int:
        """Возвращает количество дней до дедлайна."""
        today = date.today()
        delta = self.due_date - today
        return delta.days

    def is_overdue(self) -> bool:
        """Проверяет, просрочена ли задача."""
        return self.due_date < date.today() and not self.completed

    def is_today(self) -> bool:
        """Проверяет, запланирована ли задача на сегодня."""
        return self.due_date == date.today()

    def is_tomorrow(self) -> bool:
        """Проверяет, запланирована ли задача на завтра."""
        return self.due_date == date.today() + timedelta(days=1)

    def is_urgent(self) -> bool:
        """Проверяет, является ли задача срочной (3 дня или меньше)."""
        days = self.days_until_due()
        return 0 <= days <= 3 and not self.completed

    def get_status_emoji(self) -> str:
        """Возвращает эмодзи для статуса задачи."""
        if self.completed:
            return "✅"
        if self.is_overdue():
            return "❌"
        if self.is_today():
            return "🔴"
        if self.is_urgent():
            return "⚠️"
        return "📋"

    def get_priority_star(self) -> str:
        """Возвращает строку с приоритетом в виде звезд."""
        return "★" * self.priority + "☆" * (3 - self.priority)

    def get_time_info(self) -> str:
        """Возвращает информацию о времени до дедлайна."""
        if self.completed:
            return "Выполнено"

        days = self.days_until_due()

        if days < 0:
            return f"Просрочено на {abs(days)} дн."
        elif days == 0:
            return "Сегодня! 🔴"
        elif days == 1:
            return "Завтра! ⚠️"
        elif days <= 3:
            return f"{days} дня осталось ⚠️"
        elif days <= 7:
            return f"{days} дней осталось"
        else:
            return f"{days} дней осталось"

    def to_dict(self) -> dict:
        """Преобразует задачу в словарь для сохранения."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date.strftime("%Y-%m-%d"),
            'priority': self.priority,
            'category': self.category,  # ЗАДАНИЕ 1: Сохраняем категорию
            'created_at': self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            'completed': self.completed
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Создает задачу из словаря."""
        task = cls(
            title=data['title'],
            due_date=datetime.strptime(data['due_date'], "%Y-%m-%d").date(),
            description=data.get('description', ''),
            priority=data.get('priority', 2),
            category=data.get('category', 'Личное')  # ЗАДАНИЕ 1: Загружаем категорию
        )
        task.id = data['id']
        task.created_at = datetime.strptime(data['created_at'], "%Y-%m-%d %H:%M:%S")
        task.completed = data.get('completed', False)

        # Обновляем счетчик ID
        if task.id >= cls._next_id:
            cls._next_id = task.id + 1

        return task

    def __str__(self) -> str:
        status = self.get_status_emoji()
        stars = self.get_priority_star()
        time_info = self.get_time_info()

        return f"{status} [{stars}] {self.title} ({self.category}) — {time_info}"


class TaskTracker:
    """
    Класс для управления задачами.
    """

    def __init__(self, data_file: str = "tasks.json"):
        self.data_file = data_file
        self.tasks: List[Task] = []
        self.load_tasks()

    def add_task(self, title: str, due_date: date, description: str = "", priority: int = 2,
                 category: str = "Личное") -> Task:
        """Добавляет новую задачу."""
        task = Task(title, due_date, description, priority, category)
        self.tasks.append(task)
        self.save_tasks()
        print(f"\n✅ Задача добавлена: {task.title}")
        print(f"   Категория: {category}")
        print(f"   Срок: {due_date.strftime('%d.%m.%Y')}")
        return task

    def delete_task(self, task_id: int) -> bool:
        """Удаляет задачу по ID."""
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                removed = self.tasks.pop(i)
                self.save_tasks()
                print(f"\n🗑️ Задача удалена: {removed.title}")
                return True
        print(f"\n❌ Задача с ID {task_id} не найдена")
        return False

    def complete_task(self, task_id: int) -> bool:
        """Отмечает задачу как выполненную."""
        for task in self.tasks:
            if task.id == task_id:
                task.completed = True
                self.save_tasks()
                print(f"\n🎉 Поздравляю! Задача выполнена: {task.title}")
                return True
        print(f"\n❌ Задача с ID {task_id} не найдена")
        return False

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Находит задачу по ID."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def get_overdue_tasks(self) -> List[Task]:
        """Возвращает список просроченных задач."""
        return [task for task in self.tasks if task.is_overdue() and not task.completed]

    def get_today_tasks(self) -> List[Task]:
        """Возвращает список задач на сегодня."""
        return [task for task in self.tasks if task.is_today() and not task.completed]

    def get_urgent_tasks(self) -> List[Task]:
        """Возвращает список срочных задач."""
        return [task for task in self.tasks if task.is_urgent() and not task.completed]

    def get_all_active_tasks(self) -> List[Task]:
        """Возвращает все активные (невыполненные) задачи."""
        return [task for task in self.tasks if not task.completed]

    def get_completed_tasks(self) -> List[Task]:
        """Возвращает выполненные задачи."""
        return [task for task in self.tasks if task.completed]

    # ЗАДАНИЕ 1: Методы для фильтрации по категориям
    def get_tasks_by_category(self, category: str) -> List[Task]:
        """Возвращает задачи указанной категории."""
        return [task for task in self.tasks if task.category == category and not task.completed]

    def show_tasks_by_category(self):
        """Показывает задачи, сгруппированные по категориям."""
        categories = ["Учеба", "Работа", "Личное", "Спорт"]
        print("\n" + "=" * 70)
        print("📂 ЗАДАЧИ ПО КАТЕГОРИЯМ")
        print("=" * 70)

        for category in categories:
            tasks = self.get_tasks_by_category(category)
            if tasks:
                print(f"\n{category}:")
                for task in tasks:
                    days = task.days_until_due()
                    if days < 0:
                        print(f"   • {task.title} — Просрочено!")
                    elif days == 0:
                        print(f"   • {task.title} — СЕГОДНЯ!")
                    else:
                        print(f"   • {task.title} — осталось {days} дн.")

    # ЗАДАНИЕ 2: Еженедельный отчет
    def weekly_report(self):
        """Показывает еженедельный отчет."""
        print("\n" + "=" * 60)
        print("📅 ЕЖЕНЕДЕЛЬНЫЙ ОТЧЕТ")
        print("=" * 60)

        today = date.today()
        week_ago = today - timedelta(days=7)
        next_week_start = today + timedelta(days=1)
        next_week_end = today + timedelta(days=7)

        # Задачи, выполненные за последнюю неделю
        completed_last_week = [t for t in self.tasks if t.completed and t.created_at.date() >= week_ago]

        print(f"\n✅ Выполнено за неделю: {len(completed_last_week)}")
        if completed_last_week:
            for task in completed_last_week:
                print(f"   • {task.title} ({task.category})")

        # Задачи на следующую неделю
        planned_next_week = [t for t in self.tasks if
                             not t.completed and next_week_start <= t.due_date <= next_week_end]

        print(f"\n📅 Планируется на следующую неделю: {len(planned_next_week)}")
        if planned_next_week:
            for task in planned_next_week:
                print(f"   • {task.title} ({task.category}) — {task.due_date.strftime('%d.%m.%Y')}")

        # Процент выполнения
        total = len(self.tasks)
        completed = len(self.get_completed_tasks())
        completion_rate = (completed / total * 100) if total > 0 else 0

        print(f"\n📊 Общий процент выполнения: {completion_rate:.1f}%")

        if completion_rate < 30:
            print("💪 Совет: Начните с малого — выполните одну задачу сегодня!")
        elif completion_rate < 70:
            print("👍 Совет: Хороший темп! Продолжайте в том же духе!")
        else:
            print("🎉 Поздравляем! Отличный результат!")

        print("=" * 60)

    # ЗАДАНИЕ 3: Приоритетные напоминания (высокий приоритет, осталось меньше 2 дней)
    def get_high_priority_urgent(self) -> List[Task]:
        """Возвращает задачи с высоким приоритетом, у которых осталось меньше 2 дней."""
        result = []
        for task in self.tasks:
            if not task.completed and task.priority == 3:
                days = task.days_until_due()
                if 0 <= days < 2:
                    result.append(task)
        return result

    def show_high_priority_reminders(self):
        """Показывает напоминания о задачах с высоким приоритетом и дедлайном менее 2 дней."""
        tasks = self.get_high_priority_urgent()

        if tasks:
            print("\n" + "=" * 60)
            print("🔥 СРОЧНЫЕ ЗАДАЧИ ВЫСОКОГО ПРИОРИТЕТА (менее 2 дней)")
            print("=" * 60)
            for task in tasks:
                days = task.days_until_due()
                urgency = "СЕГОДНЯ!" if days == 0 else f"осталось {days} дня"
                print(f"   • {task.title} ({task.category}) — {urgency} ★★★")
        else:
            print("\n✨ Нет срочных задач с высоким приоритетом.")

    # ЗАДАНИЕ 4: Экспорт в CSV
    def export_to_csv(self, filename: str = "tasks_export.csv"):
        """Экспортирует задачи в CSV файл для открытия в Excel."""
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                fieldnames = ['ID', 'Название', 'Описание', 'Дедлайн', 'Приоритет',
                              'Категория', 'Дата создания', 'Выполнена', 'Статус']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')

                writer.writeheader()

                for task in self.tasks:
                    status = "Выполнена" if task.completed else "Активна"
                    priority_text = {1: "Низкий", 2: "Средний", 3: "Высокий"}.get(task.priority, "Средний")

                    writer.writerow({
                        'ID': task.id,
                        'Название': task.title,
                        'Описание': task.description,
                        'Дедлайн': task.due_date.strftime("%d.%m.%Y"),
                        'Приоритет': priority_text,
                        'Категория': task.category,
                        'Дата создания': task.created_at.strftime("%d.%m.%Y %H:%M"),
                        'Выполнена': "Да" if task.completed else "Нет",
                        'Статус': status
                    })

            print(f"\n✅ Задачи успешно экспортированы в файл: {filename}")
            print(f"   Файл можно открыть в Excel (разделитель - точка с запятой)")
        except Exception as e:
            print(f"\n❌ Ошибка при экспорте: {e}")

    def show_reminders(self):
        """Показывает напоминания о важных задачах."""
        print("\n" + "=" * 60)
        print("🔔 НАПОМИНАНИЯ")
        print("=" * 60)

        # Просроченные задачи
        overdue = self.get_overdue_tasks()
        if overdue:
            print("\n❌ ПРОСРОЧЕННЫЕ ЗАДАЧИ:")
            for task in overdue:
                days = abs(task.days_until_due())
                print(f"   • {task.title} ({task.category}) — просрочено на {days} дн.")

        # Задачи на сегодня
        today_tasks = self.get_today_tasks()
        if today_tasks:
            print("\n🔴 ЗАДАЧИ НА СЕГОДНЯ:")
            for task in today_tasks:
                print(f"   • {task.title} ({task.category})")

        # Срочные задачи
        urgent = self.get_urgent_tasks()
        urgent_today = [t for t in urgent if not t.is_today()]
        if urgent_today:
            print("\n⚠️ СРОЧНЫЕ ЗАДАЧИ (3 дня или меньше):")
            for task in urgent_today:
                days = task.days_until_due()
                print(f"   • {task.title} ({task.category}) — осталось {days} дн.")

        if not overdue and not today_tasks and not urgent_today:
            print("\n✨ Все задачи в порядке! Напоминаний нет.")

    def print_tasks(self, tasks: List[Task], title: str = "ЗАДАЧИ"):
        """Выводит список задач в красивой таблице."""
        if not tasks:
            print(f"\n📭 {title}: нет задач")
            return

        print("\n" + "=" * 80)
        print(f"📋 {title} (всего: {len(tasks)})")
        print("=" * 80)

        # Заголовки
        print(
            f"{'ID':>3} | {'Статус':^3} | {'Приор.':^5} | {'Категория':^10} | {'Название':<25} | {'Дедлайн':^12} | {'Осталось':<15}")
        print("-" * 80)

        # Сортируем задачи: сначала просроченные, потом срочные, потом остальные
        def sort_key(task):
            if task.completed:
                return (4, task.due_date)
            if task.is_overdue():
                return (0, task.due_date)
            if task.is_today():
                return (1, task.due_date)
            if task.is_urgent():
                return (2, task.due_date)
            return (3, task.due_date)

        sorted_tasks = sorted(tasks, key=sort_key)

        for task in sorted_tasks:
            status = task.get_status_emoji()
            stars = task.get_priority_star()
            category = task.category[:9] if len(task.category) > 10 else task.category
            due_str = task.due_date.strftime("%d.%m.%Y")
            time_info = task.get_time_info()

            # Обрезаем длинные названия
            title_display = task.title[:23] + "..." if len(task.title) > 25 else task.title

            print(
                f"{task.id:>3} | {status:^3} | {stars:^5} | {category:^10} | {title_display:<25} | {due_str:^12} | {time_info:<15}")

        print("=" * 80)

    def save_tasks(self):
        """Сохраняет задачи в JSON файл."""
        try:
            data = [task.to_dict() for task in self.tasks]
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Ошибка при сохранении: {e}")

    def load_tasks(self):
        """Загружает задачи из JSON файла."""
        if not os.path.exists(self.data_file):
            # Создаем примеры задач для демонстрации
            self._create_sample_tasks()
            return

        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self.tasks = []
            for task_data in data:
                task = Task.from_dict(task_data)
                self.tasks.append(task)

            print(f"📂 Загружено {len(self.tasks)} задач из {self.data_file}")

        except Exception as e:
            print(f"❌ Ошибка при загрузке: {e}")
            self._create_sample_tasks()

    def _create_sample_tasks(self):
        """Создает примеры задач для демонстрации с разными категориями."""
        print("📝 Созданы примеры задач для демонстрации")

        today = date.today()

        self.add_task("Сдать лабораторную работу", today, priority=3, category="Учеба")
        self.add_task("Подготовиться к экзамену", today + timedelta(days=2), "Повторить темы 1-5", priority=3,
                      category="Учеба")
        self.add_task("Купить учебник", today + timedelta(days=5), priority=2, category="Личное")
        self.add_task("Записаться на консультацию", today + timedelta(days=7), priority=1, category="Работа")
        self.add_task("Сделать презентацию", today - timedelta(days=1), "Просроченная задача", priority=2,
                      category="Работа")
        self.add_task("Пробежка", today + timedelta(days=1), priority=2, category="Спорт")

        print("✅ Примеры задач созданы!\n")


def print_menu():
    """Выводит главное меню."""
    print("\n" + "=" * 50)
    print("📅 ТРЕКЕР ЗАДАЧ С НАПОМИНАНИЯМИ")
    print("=" * 50)
    print("1.  ➕ Добавить задачу")
    print("2.  📋 Показать все задачи")
    print("3.  🔴 Показать задачи на сегодня")
    print("4.  ⚠️ Показать срочные задачи")
    print("5.  ❌ Показать просроченные задачи")
    print("6.  ✅ Отметить задачу как выполненную")
    print("7.  🗑️ Удалить задачу")
    print("8.  🔔 Показать напоминания")
    print("9.  📊 Статистика")
    print("10. 📂 Задачи по категориям (Задание 1)")
    print("11. 📅 Еженедельный отчет (Задание 2)")
    print("12. 🔥 Приоритетные напоминания (Задание 3)")
    print("13. 📎 Экспорт в CSV (Задание 4)")
    print("0.  💾 Сохранить и выйти")
    print("=" * 50)


def get_date_from_user() -> date:
    """Запрашивает у пользователя дату."""
    while True:
        date_str = input("Введите дату (ДД.ММ.ГГГГ) или Enter для сегодня: ").strip()

        if not date_str:
            return date.today()

        try:
            return datetime.strptime(date_str, "%d.%m.%Y").date()
        except ValueError:
            print("❌ Неверный формат! Используйте ДД.ММ.ГГГГ")


def get_priority_from_user() -> int:
    """Запрашивает приоритет задачи."""
    while True:
        print("\nПриоритет:")
        print("  1 — Низкий ☆")
        print("  2 — Средний ★☆")
        print("  3 — Высокий ★★")

        choice = input("Ваш выбор (1-3, Enter=2): ").strip()

        if not choice:
            return 2

        if choice in ['1', '2', '3']:
            return int(choice)

        print("❌ Неверный выбор! Введите 1, 2 или 3")


def get_category_from_user() -> str:
    """ЗАДАНИЕ 1: Запрашивает категорию задачи."""
    categories = {
        '1': "Учеба",
        '2': "Работа",
        '3': "Личное",
        '4': "Спорт"
    }

    while True:
        print("\nКатегория:")
        print("  1 — Учеба")
        print("  2 — Работа")
        print("  3 — Личное")
        print("  4 — Спорт")

        choice = input("Ваш выбор (1-4, Enter=Личное): ").strip()

        if not choice:
            return "Личное"

        if choice in categories:
            return categories[choice]

        print("❌ Неверный выбор! Введите 1, 2, 3 или 4")


def main():
    """Основная функция программы."""
    tracker = TaskTracker()

    print("=" * 60)
    print("ДОБРО ПОЖАЛОВАТЬ В ТРЕКЕР ЗАДАЧ!")
    print("=" * 60)

    # Показываем напоминания при запуске
    tracker.show_reminders()

    while True:
        print_menu()

        choice = input("\nВыберите действие: ").strip()

        # 1. Добавить задачу
        if choice == "1":
            print("\n--- ДОБАВЛЕНИЕ ЗАДАЧИ ---")
            title = input("Название задачи: ").strip()
            if not title:
                print("❌ Название не может быть пустым!")
                continue

            description = input("Описание (необязательно): ").strip()
            due_date = get_date_from_user()
            priority = get_priority_from_user()
            category = get_category_from_user()  # ЗАДАНИЕ 1: Запрашиваем категорию

            tracker.add_task(title, due_date, description, priority, category)

        # 2. Показать все задачи
        elif choice == "2":
            tasks = tracker.get_all_active_tasks()
            completed = tracker.get_completed_tasks()

            if tasks:
                tracker.print_tasks(tasks, "АКТИВНЫЕ ЗАДАЧИ")
            else:
                print("\n📭 Нет активных задач")

            if completed:
                tracker.print_tasks(completed, "ВЫПОЛНЕННЫЕ ЗАДАЧИ")

        # 3. Показать задачи на сегодня
        elif choice == "3":
            tasks = tracker.get_today_tasks()
            if tasks:
                tracker.print_tasks(tasks, "ЗАДАЧИ НА СЕГОДНЯ")
            else:
                print("\n🎉 На сегодня задач нет! Можно отдохнуть.")

        # 4. Показать срочные задачи
        elif choice == "4":
            tasks = tracker.get_urgent_tasks()
            if tasks:
                tracker.print_tasks(tasks, "СРОЧНЫЕ ЗАДАЧИ (3 дня или меньше)")
            else:
                print("\n✨ Нет срочных задач. Всё в порядке!")

        # 5. Показать просроченные задачи
        elif choice == "5":
            tasks = tracker.get_overdue_tasks()
            if tasks:
                tracker.print_tasks(tasks, "ПРОСРОЧЕННЫЕ ЗАДАЧИ")
                print("\n⚠️ Внимание! Эти задачи нужно выполнить как можно скорее!")
            else:
                print("\n✅ Нет просроченных задач. Отлично!")

        # 6. Отметить задачу как выполненную
        elif choice == "6":
            tasks = tracker.get_all_active_tasks()
            if not tasks:
                print("\n📭 Нет активных задач для отметки")
                continue

            tracker.print_tasks(tasks, "АКТИВНЫЕ ЗАДАЧИ")

            try:
                task_id = int(input("\nВведите ID задачи для отметки: "))
                tracker.complete_task(task_id)
            except ValueError:
                print("❌ Неверный ID!")

        # 7. Удалить задачу
        elif choice == "7":
            if not tracker.tasks:
                print("\n📭 Нет задач для удаления")
                continue

            tracker.print_tasks(tracker.tasks, "ВСЕ ЗАДАЧИ")

            try:
                task_id = int(input("\nВведите ID задачи для удаления: "))
                tracker.delete_task(task_id)
            except ValueError:
                print("❌ Неверный ID!")

        # 8. Показать напоминания
        elif choice == "8":
            tracker.show_reminders()

        # 9. Статистика
        elif choice == "9":
            print("\n" + "=" * 50)
            print("📊 СТАТИСТИКА")
            print("=" * 50)

            total = len(tracker.tasks)
            active = len(tracker.get_all_active_tasks())
            completed = len(tracker.get_completed_tasks())
            overdue = len(tracker.get_overdue_tasks())
            today_tasks = len(tracker.get_today_tasks())
            urgent = len(tracker.get_urgent_tasks())

            print(f"   Всего задач: {total}")
            print(
                f"   ✅ Выполнено: {completed} ({completed / total * 100:.1f}% из {total})" if total > 0 else "   ✅ Выполнено: 0")
            print(f"   🔄 Активных: {active}")
            print(f"   ❌ Просрочено: {overdue}")
            print(f"   📅 На сегодня: {today_tasks}")
            print(f"   ⚠️ Срочных: {urgent}")

            # Статистика по категориям (ЗАДАНИЕ 1)
            print("\n📂 По категориям:")
            categories = ["Учеба", "Работа", "Личное", "Спорт"]
            for cat in categories:
                cat_count = len([t for t in tracker.tasks if t.category == cat and not t.completed])
                if cat_count > 0:
                    print(f"   {cat}: {cat_count} активных задач")

            if active > 0:
                completion_rate = (completed / total) * 100
                if completion_rate < 30:
                    print("\n💪 Начни с малого — выполни одну задачу сегодня!")
                elif completion_rate < 70:
                    print("\n👍 Хороший темп! Продолжай в том же духе!")
                else:
                    print("\n🎉 Отличный результат! Ты почти всё сделал!")

            print("=" * 50)

        # 10. Задачи по категориям (ЗАДАНИЕ 1)
        elif choice == "10":
            tracker.show_tasks_by_category()

        # 11. Еженедельный отчет (ЗАДАНИЕ 2)
        elif choice == "11":
            tracker.weekly_report()

        # 12. Приоритетные напоминания (ЗАДАНИЕ 3)
        elif choice == "12":
            tracker.show_high_priority_reminders()

        # 13. Экспорт в CSV (ЗАДАНИЕ 4)
        elif choice == "13":
            filename = input("Введите имя файла (Enter для tasks_export.csv): ").strip()
            if not filename:
                filename = "tasks_export.csv"
            if not filename.endswith('.csv'):
                filename += '.csv'
            tracker.export_to_csv(filename)

        # 0. Выход
        elif choice == "0":
            print("\n💾 Сохранение данных...")
            tracker.save_tasks()
            print("👋 До свидания! Хорошего дня!")
            break

        else:
            print("❌ Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    main()