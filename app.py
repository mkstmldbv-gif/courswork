import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import traceback
import os
import pandas as pd

# ИМПОРТЫ
from schedule_service import ScheduleService
from user_service import UserService, hash_password_simple
from ticket_service import TicketService
from pdf_service import generate_ticket_pdf
from models import City, Schedule, Train, Route
from database import SessionLocal


# --- 1. БИЛЕТ САТЫП АЛУ ТЕРЕЗЕСІ (ОКНО ПОКУПКИ) ---
class BuyTicketWindow(tk.Toplevel):
    def __init__(self, master, schedule: Schedule, calculated_price: str):
        super().__init__(master)
        self.title("Билет сатып алу")
        self.geometry("400x450")
        self.schedule = schedule
        self.price_text = calculated_price
        self.ticket_service = TicketService()

        vcmd = (self.register(self.validate_number), '%P')

        tk.Label(self, text=f"Рейс: {schedule.route.departure_city.name} -> {schedule.route.arrival_city.name}",
                 font=("Arial", 10, "bold")).pack(pady=10)
        tk.Label(self, text=f"Пойыз: {schedule.train.train_number}").pack()

        tk.Label(self, text="Жолаушының Аты-жөні (ФИО):").pack(pady=(5, 0))
        self.name_entry = tk.Entry(self)
        self.name_entry.pack()

        tk.Label(self, text="Паспорт (сандар):").pack(pady=(5, 0))
        self.passport_entry = tk.Entry(self, validate='key', validatecommand=vcmd)
        self.passport_entry.pack()

        tk.Label(self, text="Вагон нөмірі (сандар):").pack(pady=(5, 0))
        self.carriage_entry = tk.Entry(self, validate='key', validatecommand=vcmd)
        self.carriage_entry.pack()

        tk.Label(self, text="Орын (сандар):").pack(pady=(5, 0))
        self.seat_entry = tk.Entry(self, validate='key', validatecommand=vcmd)
        self.seat_entry.pack()

        tk.Label(self, text=f"Төлем сомасы: {self.price_text} ₸", font=("Arial", 14, "bold"), fg="green").pack(pady=20)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Сатып алу", command=self.buy_ticket_logic, bg="#4CAF50", fg="white", width=15).pack(
            side='left', padx=5)
        tk.Button(btn_frame, text="Болдырмау", command=self.destroy, width=10).pack(side='left', padx=5)

    def validate_number(self, value_if_allowed):
        return value_if_allowed.isdigit() or value_if_allowed == ""

    def buy_ticket_logic(self):
        full_name = self.name_entry.get().strip()
        passport = self.passport_entry.get().strip()
        carriage = self.carriage_entry.get().strip()
        seat = self.seat_entry.get().strip()

        if not all([full_name, passport, carriage, seat]):
            messagebox.showwarning("Қате", "Барлық өрістерді толтырыңыз!")
            return

        if self.ticket_service.is_seat_taken(self.schedule.id, int(carriage), seat):
            messagebox.showerror("Қате", f"{carriage}-вагондағы {seat}-орын бос емес!")
            return

        passenger = self.ticket_service.find_or_create_passenger(full_name, passport)
        if not passenger:
            messagebox.showerror("Қате", "Жолаушыны тіркеу қатесі.")
            return

        try:
            price_float = float(self.price_text)
            if self.ticket_service.buy_ticket(self.schedule.id, passenger.id, int(carriage), seat, price_float):
                user_profile = os.environ['USERPROFILE']
                desktop = os.path.join(user_profile, 'Desktop')
                if not os.path.exists(desktop):
                    desktop = os.path.join(user_profile, 'OneDrive', 'Desktop')
                    if not os.path.exists(desktop): desktop = os.getcwd()

                filename = os.path.join(desktop, f"Ticket_{passport}.pdf")
                try:
                    generate_ticket_pdf(filename, full_name, self.schedule.train.train_number,
                                        f"{self.schedule.route.departure_city.name} - {self.schedule.route.arrival_city.name}",
                                        self.schedule.departure_time.strftime("%Y-%m-%d %H:%M"),
                                        f"Carriage {carriage} Seat {seat}", str(price_float))
                    messagebox.showinfo("Сәтті", f"Билет сатып алынды!\nФайл: {filename}")
                except:
                    messagebox.showinfo("Сәтті", "Билет сатып алынды (PDF жасалмады)")
                self.destroy()
            else:
                messagebox.showerror("Қате", "Дерекқор қатесі")
        except ValueError:
            messagebox.showerror("Қате", "Деректер дұрыс емес")


# --- РЕЙС ҚОСУ ТЕРЕЗЕСІ (ОКНО ДОБАВЛЕНИЯ) ---
class AddScheduleWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Рейс қосу")
        self.geometry("500x400")
        self.service = ScheduleService()

        self.trains = self.service.get_all_trains()
        self.routes = self.service.get_all_routes()
        self.train_map = {t.train_number: t.id for t in self.trains}
        self.route_map = {f"{r.departure_city.name} -> {r.arrival_city.name}": r.id for r in self.routes}

        tk.Label(self, text="Пойызды таңдаңыз:").pack(pady=(10, 0))
        self.train_combo = ttk.Combobox(self, values=list(self.train_map.keys()), state="readonly")
        self.train_combo.pack()

        tk.Label(self, text="Бағытты таңдаңыз:").pack(pady=(10, 0))
        self.route_combo = ttk.Combobox(self, values=list(self.route_map.keys()), state="readonly", width=40)
        self.route_combo.pack()

        tk.Label(self, text="Жөнелту уақыты (YYYY-MM-DD HH:MM):").pack(pady=(10, 0))
        self.dep_entry = tk.Entry(self, width=30)
        self.dep_entry.insert(0, "2025-10-30 12:00")
        self.dep_entry.pack()

        tk.Label(self, text="Келу уақыты (YYYY-MM-DD HH:MM):").pack(pady=(10, 0))
        self.arr_entry = tk.Entry(self, width=30)
        self.arr_entry.insert(0, "2025-10-31 08:00")
        self.arr_entry.pack()

        tk.Label(self, text="Платформа:").pack(pady=(10, 0))
        self.platform_entry = tk.Entry(self)
        self.platform_entry.pack()

        tk.Button(self, text="Сақтау", command=self.save, bg="#4CAF50", fg="white").pack(pady=20)

    def save(self):
        train_name = self.train_combo.get()
        route_name = self.route_combo.get()
        dep_str = self.dep_entry.get()
        arr_str = self.arr_entry.get()
        platform = self.platform_entry.get()

        if not all([train_name, route_name, dep_str, arr_str]):
            messagebox.showwarning("Қате", "Барлық өрістерді толтырыңыз")
            return

        try:
            dep_dt = datetime.strptime(dep_str, "%Y-%m-%d %H:%M")
            arr_dt = datetime.strptime(arr_str, "%Y-%m-%d %H:%M")
            t_id = self.train_map[train_name]
            r_id = self.route_map[route_name]

            if self.service.create_schedule(t_id, r_id, dep_dt, arr_dt, platform):
                messagebox.showinfo("Сәтті", "Рейс қосылды!")
                self.master.load_schedules()
                self.destroy()
            else:
                messagebox.showerror("Қате", "Сақтау кезінде қате шықты")
        except ValueError:
            messagebox.showerror("Қате", "Уақыт форматы қате!")


# --- РЕЙСТІ ӨЗГЕРТУ ТЕРЕЗЕСІ (ОКНО РЕДАКТИРОВАНИЯ) ---
class EditScheduleWindow(tk.Toplevel):
    def __init__(self, master, schedule: Schedule):
        super().__init__(master)
        self.title("Рейсті өзгерту")
        self.geometry("500x400")
        self.service = ScheduleService()
        self.schedule = schedule

        self.trains = self.service.get_all_trains()
        self.routes = self.service.get_all_routes()
        self.train_map = {t.train_number: t.id for t in self.trains}
        self.route_map = {f"{r.departure_city.name} -> {r.arrival_city.name}": r.id for r in self.routes}

        self.id_train_map = {t.id: t.train_number for t in self.trains}
        self.id_route_map = {r.id: f"{r.departure_city.name} -> {r.arrival_city.name}" for r in self.routes}

        tk.Label(self, text="Пойызды таңдаңыз:").pack(pady=(10, 0))
        self.train_combo = ttk.Combobox(self, values=list(self.train_map.keys()), state="readonly")
        self.train_combo.set(self.id_train_map.get(schedule.train_id, ""))
        self.train_combo.pack()

        tk.Label(self, text="Бағытты таңдаңыз:").pack(pady=(10, 0))
        self.route_combo = ttk.Combobox(self, values=list(self.route_map.keys()), state="readonly", width=40)
        self.route_combo.set(self.id_route_map.get(schedule.route_id, ""))
        self.route_combo.pack()

        tk.Label(self, text="Жөнелту уақыты (YYYY-MM-DD HH:MM):").pack(pady=(10, 0))
        self.dep_entry = tk.Entry(self, width=30)
        self.dep_entry.insert(0, schedule.departure_time.strftime("%Y-%m-%d %H:%M"))
        self.dep_entry.pack()

        tk.Label(self, text="Келу уақыты (YYYY-MM-DD HH:MM):").pack(pady=(10, 0))
        self.arr_entry = tk.Entry(self, width=30)
        self.arr_entry.insert(0, schedule.arrival_time.strftime("%Y-%m-%d %H:%M"))
        self.arr_entry.pack()

        tk.Label(self, text="Платформа:").pack(pady=(10, 0))
        self.platform_entry = tk.Entry(self)
        if schedule.platform_number: self.platform_entry.insert(0, schedule.platform_number)
        self.platform_entry.pack()

        tk.Button(self, text="Өзгерістерді сақтау", command=self.save, bg="#FFA500", fg="white").pack(pady=20)

    def save(self):
        train_name = self.train_combo.get()
        route_name = self.route_combo.get()
        dep_str = self.dep_entry.get()
        arr_str = self.arr_entry.get()
        platform = self.platform_entry.get()

        if not all([train_name, route_name, dep_str, arr_str]):
            messagebox.showwarning("Қате", "Барлық өрістерді толтырыңыз")
            return

        try:
            dep_dt = datetime.strptime(dep_str, "%Y-%m-%d %H:%M")
            arr_dt = datetime.strptime(arr_str, "%Y-%m-%d %H:%M")
            t_id = self.train_map[train_name]
            r_id = self.route_map[route_name]

            if self.service.update_schedule(self.schedule.id, t_id, r_id, dep_dt, arr_dt, platform):
                messagebox.showinfo("Сәтті", "Рейс жаңартылды!")
                self.master.load_schedules()
                self.destroy()
            else:
                messagebox.showerror("Қате", "Жаңарту кезінде қате шықты")
        except ValueError:
            messagebox.showerror("Қате", "Уақыт форматы қате!")


# --- ЕСЕПТЕР ТЕРЕЗЕСІ (ОКНО ОТЧЕТОВ) ---
class AdminReportWindow(tk.Toplevel):
    def __init__(self, master, user):
        super().__init__(master)
        self.title("Сатылым есептері")
        self.geometry("1000x600")
        self.ticket_service = TicketService()

        toolbar = tk.Frame(self, bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Button(toolbar, text="Жаңарту", command=self.load_tickets).pack(side='left', padx=5, pady=5)
        tk.Button(toolbar, text="Excel-ге жүктеу", command=self.export_excel, bg="#90EE90").pack(side='left', padx=5,
                                                                                                 pady=5)
        tk.Button(toolbar, text="Жабу", command=self.destroy, bg="#ffcccc").pack(side='right', padx=5, pady=5)

        columns = ("id", "passenger", "passport", "train", "route", "date", "seat", "price")
        self.tree = ttk.Treeview(self, columns=columns, show='headings')
        self.tree.pack(fill='both', expand=True, padx=10, pady=5)

        headers = ["ID", "Жолаушы", "Паспорт", "Пойыз", "Бағыт", "Күні", "Вагон/Орын", "Бағасы"]
        for i, col in enumerate(columns):
            self.tree.heading(col, text=headers[i])
            self.tree.column(col, width=100)

        self.load_tickets()

    def load_tickets(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        self.all_tickets = self.ticket_service.get_all_sold_tickets()

        for t in self.all_tickets:
            self.tree.insert("", "end", values=(
                t.id, f"{t.passenger.last_name} {t.passenger.first_name}", t.passenger.passport_number,
                t.schedule.train.train_number,
                f"{t.schedule.route.departure_city.name} -> {t.schedule.route.arrival_city.name}",
                t.schedule.departure_time.strftime("%d.%m %H:%M"),
                f"В:{t.carriage_number} О:{t.seat_number}", f"{t.price:.0f}"
            ))

    def export_excel(self):
        if not self.all_tickets:
            messagebox.showwarning("Бос", "Экспортталатын деректер жоқ")
            return

        user_profile = os.environ['USERPROFILE']
        desktop = os.path.join(user_profile, 'Desktop')
        if not os.path.exists(desktop): desktop = os.getcwd()
        filename = os.path.join(desktop, f"Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx")

        try:
            data = []
            for t in self.all_tickets:
                data.append({
                    "ID": t.id,
                    "Жолаушы": f"{t.passenger.last_name} {t.passenger.first_name}",
                    "Паспорт": t.passenger.passport_number,
                    "Пойыз": t.schedule.train.train_number,
                    "Бағыт": f"{t.schedule.route.departure_city.name} -> {t.schedule.route.arrival_city.name}",
                    "Жөнелту күні": t.schedule.departure_time,
                    "Вагон": t.carriage_number,
                    "Орын": t.seat_number,
                    "Бағасы": float(t.price)
                })

            df = pd.DataFrame(data)
            df.to_excel(filename, index=False)
            messagebox.showinfo("Сәтті", f"Есеп жұмыс үстеліне сақталды:\n{filename}")
        except Exception as e:
            messagebox.showerror("Қате", f"Excel файлын құру қатесі: {e}")


# --- БАСТЫ ТЕРЕЗЕ (ГЛАВНОЕ ОКНО) ---
class MainAppWindow(tk.Toplevel):
    def __init__(self, master, user):
        super().__init__(master)
        self.master = master
        self.title(f"ТЖ Кассасы - {user.username} ({user.role})")
        self.geometry("1100x600")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.user = user
        self.schedule_service = ScheduleService()
        self.cities = self._load_cities()
        self.schedule_map = {}

        self.selected_dep = tk.StringVar(value="Барлық қалалар")
        self.selected_arr = tk.StringVar(value="Барлық қалалар")
        self.column_titles = {"id": "ID", "train": "Пойыз", "route": "Бағыт", "time": "Жөнелту", "distance": "Км",
                              "price": "Бағасы (тг)"}

        self._setup_ui()
        self.load_schedules()

    def _on_close(self):
        self.destroy()
        self.master.deiconify()

    def _load_cities(self):
        db = SessionLocal()
        try:
            cities = db.query(City).all()
            return {c.name: c.id for c in cities}
        except:
            return {}
        finally:
            db.close()

    def _setup_ui(self):
        top_frame = tk.Frame(self, pady=10)
        top_frame.pack(fill='x')
        city_list = ["Барлық қалалар"] + sorted(self.cities.keys())
        tk.Label(top_frame, text="Қайдан:").pack(side='left', padx=5)
        ttk.OptionMenu(top_frame, self.selected_dep, "Барлық қалалар", *city_list).pack(side='left')
        tk.Label(top_frame, text="Қайда:").pack(side='left', padx=5)
        ttk.OptionMenu(top_frame, self.selected_arr, "Барлық қалалар", *city_list).pack(side='left')
        tk.Button(top_frame, text="Іздеу", command=self.load_schedules).pack(side='left', padx=20)

        cols = ("id", "train", "route", "time", "distance", "price")
        self.tree = ttk.Treeview(self, columns=cols, show='headings')
        self.tree.pack(fill='both', expand=True, padx=10)
        for col_id, title in self.column_titles.items():
            self.tree.heading(col_id, text=title, command=lambda c=col_id: self.sort_column(c, False))
        self.tree.column("id", width=30)

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill='x', padx=10, pady=10)

        if self.user.role.lower() == 'admin':
            tk.Label(btn_frame, text="[Әкімші режимі]", fg="red", font=("Arial", 10, "bold")).pack(side='left')
            tk.Button(btn_frame, text="Қосу", command=self.open_add_schedule, bg="#90EE90").pack(side='left', padx=5)
            tk.Button(btn_frame, text="Өзгерту", command=self.open_edit_schedule, bg="#FFA500").pack(side='left',
                                                                                                     padx=5)
            tk.Button(btn_frame, text="Жою", command=self.delete_schedule_logic, bg="#ffcccc").pack(side='left', padx=5)

            tk.Button(btn_frame, text="Есептер", command=self.open_admin_reports, bg="lightblue").pack(side='right',
                                                                                                       padx=5)
        else:
            tk.Button(btn_frame, text="Билет сатып алу", command=self.open_buy_window, height=2, bg="#ddd").pack(
                fill='x')

    def sort_column(self, col, reverse):
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        l.sort(key=lambda t: float(t[0]) if col in ("id", "distance", "price") else t[0], reverse=reverse)
        for index, (val, k) in enumerate(l): self.tree.move(k, '', index)
        self.tree.heading(col, command=lambda: self.sort_column(col, not reverse))

    def load_schedules(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        self.schedule_map = {}
        dep_id = self.cities.get(self.selected_dep.get())
        arr_id = self.cities.get(self.selected_arr.get())
        try:
            schedules = self.schedule_service.filter_schedules(dep_id, arr_id, None)
        except:
            return
        for s in schedules:
            dist = s.route.distance if s.route.distance else 0
            price = dist * 25
            row_id = str(s.id)
            self.schedule_map[row_id] = s
            self.tree.insert("", "end", iid=row_id, values=(
                s.id, s.train.train_number,
                f"{s.route.departure_city.name} -> {s.route.arrival_city.name}",
                s.departure_time.strftime("%d.%m %H:%M"), f"{dist:.0f}", f"{price:.0f}"
            ))

    def open_buy_window(self):
        sel = self.tree.focus()
        if sel: BuyTicketWindow(self, self.schedule_map[sel], self.tree.item(sel, 'values')[5])

    def open_add_schedule(self):
        AddScheduleWindow(self)

    def open_admin_reports(self):
        AdminReportWindow(self, self.user)

    def open_edit_schedule(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("!", "Рейсті таңдаңыз")
            return
        EditScheduleWindow(self, self.schedule_map[sel])

    def delete_schedule_logic(self):
        sel = self.tree.focus()
        if not sel: return
        if messagebox.askyesno("Жою", "Бұл рейсті жоюға сенімдісіз бе?"):
            try:
                db = SessionLocal()
                db.query(Schedule).filter(Schedule.id == self.schedule_map[sel].id).delete()
                db.commit()
                db.close()
                self.load_schedules()
                messagebox.showinfo("Сәтті", "Рейс жойылды")
            except:
                messagebox.showerror("Қате", "Жою мүмкін емес (билеттер бар болуы мүмкін)")


# --- КІРУ ТЕРЕЗЕСІ (LOGIN) ---
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Жүйеге кіру")
        self.geometry("300x250")
        tk.Label(self, text="Логин:").pack(pady=5)
        self.e_u = tk.Entry(self);
        self.e_u.pack()
        tk.Label(self, text="Құпия сөз:").pack(pady=5)
        self.e_p = tk.Entry(self, show="*");
        self.e_p.pack()
        tk.Button(self, text="Кіру", command=self.auth).pack(pady=20)

    def auth(self):
        u = self.e_u.get()
        user = UserService.authenticate(u, hash_password_simple(self.e_p.get()))
        if user:
            self.withdraw()
            MainAppWindow(self, user)
        else:
            messagebox.showerror("Қате", "Логин немесе құпия сөз қате")


if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()