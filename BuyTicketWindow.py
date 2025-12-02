# ... app.py ... (после MainAppWindow)

from ticket_service import TicketService

class BuyTicketWindow(tk.Toplevel):
    def __init__(self, master, schedule: Schedule):
        super().__init__(master)
        self.title("Покупка билета")
        self.geometry("400x350")
        self.schedule = schedule
        self.ticket_service = TicketService()

        self._setup_ui()

    def _setup_ui(self):
        # Информация о рейсе
        route_info = f"Рейс №{self.schedule.train.train_number}: {self.schedule.route.departure_city.name} -> {self.schedule.route.arrival_city.name}"
        tk.Label(self, text=route_info, font=("Arial", 12, "bold")).pack(pady=10)

        # Фрейм для полей
        input_frame = tk.Frame(self)
        input_frame.pack(padx=20, pady=10)

        # Поля ввода
        tk.Label(input_frame, text="ФИО Пассажира:").grid(row=0, column=0, sticky="w", pady=5)
        self.full_name_entry = tk.Entry(input_frame)
        self.full_name_entry.grid(row=0, column=1, padx=5)

        tk.Label(input_frame, text="Номер паспорта:").grid(row=1, column=0, sticky="w", pady=5)
        self.passport_entry = tk.Entry(input_frame)
        self.passport_entry.grid(row=1, column=1, padx=5)

        tk.Label(input_frame, text="Номер места:").grid(row=2, column=0, sticky="w", pady=5)
        self.seat_entry = tk.Entry(input_frame)
        self.seat_entry.grid(row=2, column=1, padx=5)

        tk.Label(input_frame, text="Цена (фиктивная 3500):").grid(row=3, column=0, sticky="w", pady=5)
        self.price_label = tk.Label(input_frame, text="3500.00")
        self.price_label.grid(row=3, column=1, padx=5)

        # Кнопки
        button_frame = tk.Frame(self)
        button_frame.pack(pady=15)
        tk.Button(button_frame, text="Купить", command=self.handle_purchase, bg="green", fg="white").pack(side='left', padx=10)
        tk.Button(button_frame, text="Отмена", command=self.destroy).pack(side='left', padx=10)

        self.message_label = tk.Label(self, text="", fg="red")
        self.message_label.pack(pady=5)


    def handle_purchase(self):
        full_name = self.full_name_entry.get().strip()
        passport = self.passport_entry.get().strip()
        seat = self.seat_entry.get().strip()
        price = 3500.00 # Используем фиктивную цену

        if not all([full_name, passport, seat]):
            self.message_label.config(text="Заполните все поля.")
            return

        # 1. Найти или создать пассажира
        passenger = self.ticket_service.find_or_create_passenger(full_name, passport)

        if not passenger:
            self.message_label.config(text="Ошибка: Не удалось зарегистрировать пассажира.")
            return

        # 2. Купить билет
        if self.ticket_service.buy_ticket(self.schedule, passenger, seat, price):
            messagebox.showinfo("Успех", "Билет успешно куплен!")
            self.destroy() # Закрыть окно
        else:
            self.message_label.config(text="Ошибка: Билет не оформлен (проверьте консоль).")

    # 3. Обновление MainAppWindow
    # В классе MainAppWindow, замените заглушку в методе handle_buy_ticket:
    # ...
    def handle_buy_ticket(self):
        selected_item = self.schedule_tree.focus()
        if not selected_item:
            messagebox.showerror("Ошибка", "Выберите рейс в таблице.")
            return

        selected_schedule = self.schedule_tree.item(selected_item)['iid']

        # ОТКРЫТИЕ ОКНА ПОКУПКИ
        BuyTicketWindow(self, selected_schedule) # Теперь открываем реальное окно