# app.py

import tkinter as tk
from tkinter import messagebox
from tkinter import ttk # Для таблиц (Treeview)
from user_service import UserService, hash_password_simple
from schedule_service import ScheduleService
from models import City # Чтобы использовать объекты City для ComboBox

# ... (Определение класса LoginWindow) ...

# ------------------------------------------------------------------
# ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ
# ------------------------------------------------------------------

class MainAppWindow(tk.Toplevel):

    def __init__(self, master, user: dict):
        # 1. Корректный вызов super()
        super().__init__(master)

        # 2. Сохранение ссылки на LoginWindow (родителя)
        self.master = master # <--- ОБЯЗАТЕЛЬНО

        self.title(f"Расписание поездов (Роль: {user.role})")
        self.geometry("1000x600")

        # 3. Регистрация обработчика закрытия окна
        self.protocol("WM_DELETE_WINDOW", self._on_close) # <--- ОБЯЗАТЕЛЬНО

        self.user = user
        self.schedule_service = ScheduleService()
        self.cities = self._load_cities()

        self._setup_ui()
        self.load_schedules()

    # 4. Не забудьте определить _on_close в том же классе
    def _on_close(self):
        self.destroy()
        self.master.deiconify() # Возвращаем LoginWindow

    # ... (остальные методы) ...

    def _load_cities(self):
        # Предполагается, что у вас есть CityService, но для простоты используем SessionLocal
        from database import SessionLocal
        db = SessionLocal()
        try:
            all_cities = db.query(City).all()
            # Добавляем "Все города" как фиктивный элемент (id=None)
            all_cities.insert(0, City(id=None, name="Все города"))
            return all_cities
        finally:
            db.close()

    def _setup_ui(self):
        # 1. ПАНЕЛЬ ФИЛЬТРАЦИИ (Frame)
        filter_frame = tk.Frame(self)
        filter_frame.pack(fill='x', padx=10, pady=10)

        # Комбобоксы для городов
        tk.Label(filter_frame, text="Отправление:").pack(side='left', padx=5)
        self.departure_combo = ttk.Combobox(filter_frame, values=[c.name for c in self.cities], state="readonly")
        self.departure_combo.set("Все города")
        self.departure_combo.pack(side='left', padx=10)

        tk.Label(filter_frame, text="Прибытие:").pack(side='left', padx=5)
        self.arrival_combo = ttk.Combobox(filter_frame, values=[c.name for c in self.cities], state="readonly")
        self.arrival_combo.set("Все города")
        self.arrival_combo.pack(side='left', padx=10)

        # Кнопка поиска
        search_button = tk.Button(filter_frame, text="Найти", command=self.search_schedules)
        search_button.pack(side='left', padx=10)

        # 2. ТАБЛИЦА (Treeview)
        columns = ("№ Поезда", "Маршрут", "Тип", "Отправление", "Прибытие", "Цена")
        self.schedule_tree = ttk.Treeview(self, columns=columns, show='headings')

        # Настройка заголовков колонок
        for col in columns:
            self.schedule_tree.heading(col, text=col)
            self.schedule_tree.column(col, width=150, anchor='center')

        self.schedule_tree.pack(expand=True, fill='both', padx=10, pady=5)

        # 3. ПАНЕЛЬ ДЕЙСТВИЙ
        action_frame = tk.Frame(self)
        action_frame.pack(fill='x', padx=10, pady=10)

        buy_button = tk.Button(action_frame, text="Купить билет", command=self.handle_buy_ticket)
        buy_button.pack(side='left', padx=10)

    def _get_selected_city_id(self, combo: ttk.Combobox):
        selected_name = combo.get()
        if selected_name == "Все города":
            return None
        # Поиск ID по имени города
        for city in self.cities:
            if city.name == selected_name:
                return city.id
        return None

    def load_schedules(self):
        """Загружает все расписание в таблицу."""
        schedules = self.schedule_service.get_all_schedules()
        self._populate_treeview(schedules)

    def search_schedules(self):
        """Обрабатывает поиск по фильтрам."""
        dep_id = self._get_selected_city_id(self.departure_combo)
        arr_id = self._get_selected_city_id(self.arrival_combo)

        # Дата пока не реализована в UI, но логика в Service готова

        filtered_schedules = self.schedule_service.filter_schedules(dep_id, arr_id, None)
        self._populate_treeview(filtered_schedules)

        messagebox.showinfo("Поиск", f"Найдено {len(filtered_schedules)} рейсов.")

    def _populate_treeview(self, schedules):
        # Очищаем таблицу перед загрузкой новых данных
        for item in self.schedule_tree.get_children():
            self.schedule_tree.delete(item)

        for schedule in schedules:
            # Создаем удобный кортеж данных для вставки
            data = (
                schedule.train.train_number,
                f"{schedule.route.departure_city.name} - {schedule.route.arrival_city.name}",
                schedule.train.train_type.type_name,
                schedule.departure_time.strftime("%d.%m %H:%M"),
                schedule.arrival_time.strftime("%d.%m %H:%M"),
                "ЦЕНА" # Цена должна браться из дополнительной логики или таблицы
            )
            # Вставляем строку, сохраняя объект Schedule в iid (скрытые данные)
            self.schedule_tree.insert('', tk.END, values=data, iid=schedule)

    def handle_buy_ticket(self):
        selected_item = self.schedule_tree.focus()
        if not selected_item:
            messagebox.showerror("Ошибка", "Выберите рейс в таблице.")
            return

        # Извлекаем объект Schedule, сохраненный в iid
        selected_schedule = self.schedule_tree.item(selected_item)['iid']

        # Открыть окно покупки билета
        # BuyTicketWindow(self, selected_schedule) # Этот класс будет создан следующим шагом
        messagebox.showinfo("Покупка", f"Выбран рейс: {selected_schedule.train.train_number}. (Открытие окна покупки...)")


# ------------------------------------------------------------------
# ОБНОВЛЕНИЕ LOGINWINDOW (Переход)
# ------------------------------------------------------------------

class LoginWindow(tk.Tk):
    # ... (код __init__ и handle_login) ...

    def handle_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        # ... (логика аутентификации) ...
        user = UserService.authenticate(username, hashed_input) # Предполагается, что UserService работает

        if user:
            # Заменяем сообщение на открытие главного окна
            self.withdraw() # Скрываем окно логина
            # Передаем объект пользователя в главное окно
            MainAppWindow(self, user).mainloop()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль.")

# if __name__ == "__main__":
#     login_app = LoginWindow()
#     login_app.mainloop()
    # ... внутри класса MainAppWindow ...

    def handle_buy_ticket(self):
        selected_item = self.schedule_tree.focus()
        if not selected_item:
            messagebox.showerror("Ошибка", "Выберите рейс в таблице.")
            return

        # Извлекаем объект Schedule, сохраненный в iid
        selected_schedule = self.schedule_tree.item(selected_item)['iid']

        # --- ФАКТИЧЕСКОЕ ОТКРЫТИЕ ОКНА ПОКУПКИ ---
        BuyTicketWindow(self, selected_schedule)
        # BuyTicketWindow должен быть импортирован в начале app.py