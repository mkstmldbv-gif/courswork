from database import SessionLocal
from models import Ticket, Passenger, Schedule, Train, Route, City
from sqlalchemy.orm import joinedload
from sqlalchemy import and_

class TicketService:

    @staticmethod
    def find_or_create_passenger(full_name: str, passport_number: str) -> Passenger | None:
        """
        Находит пассажира по паспорту или создает нового.
        Автоматически разделяет 'Иван Иванов' на Имя и Фамилию.
        """
        db = SessionLocal()
        try:
            # 1. Ищем пассажира
            passenger = db.query(Passenger).filter(Passenger.passport_number == passport_number).first()
            if passenger:
                return passenger

            # 2. Если нет - создаем. Разделяем ФИО.
            parts = full_name.split()
            if len(parts) >= 2:
                f_name = parts[0]
                l_name = " ".join(parts[1:])
            else:
                f_name = full_name
                l_name = "-" # Заглушка, если фамилию не ввели

            new_passenger = Passenger(
                first_name=f_name,
                last_name=l_name,
                passport_number=passport_number
            )
            db.add(new_passenger)
            db.commit()
            db.refresh(new_passenger)
            return new_passenger

        except Exception as e:
            db.rollback()
            print(f"Ошибка с пассажиром: {e}")
            return None
        finally:
            db.close()

    @staticmethod
    def is_seat_taken(schedule_id: int, carriage: int, seat: str) -> bool:
        """Проверяет, занято ли место в конкретном вагоне на конкретный рейс."""
        db = SessionLocal()
        try:
            ticket = db.query(Ticket).filter(
                Ticket.schedule_id == schedule_id,
                Ticket.carriage_number == carriage,
                Ticket.seat_number == seat
            ).first()
            return ticket is not None # Вернет True, если билет найден (место занято)
        finally:
            db.close()

    @staticmethod
    def buy_ticket(schedule_id: int, passenger_id: int, carriage_number: int, seat_number: str, price: float) -> bool:
        """Оформляет покупку билета."""
        db = SessionLocal()
        try:
            new_ticket = Ticket(
                schedule_id=schedule_id,
                passenger_id=passenger_id,
                carriage_number=carriage_number,
                seat_number=seat_number,
                price=price
            )
            db.add(new_ticket)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            print(f"Ошибка при покупке билета: {e}")
            return False
        finally:
            db.close()

    @staticmethod
    def get_all_sold_tickets():
        """
        Возвращает ВСЕ билеты для Админ-панели.
        Делает JOIN таблиц, чтобы получить имена и названия, а не просто ID.
        """
        db = SessionLocal()
        try:
            tickets = db.query(Ticket).options(
                joinedload(Ticket.passenger),
                joinedload(Ticket.schedule).joinedload(Schedule.train),
                joinedload(Ticket.schedule).joinedload(Schedule.route).joinedload(Route.departure_city),
                joinedload(Ticket.schedule).joinedload(Schedule.route).joinedload(Route.arrival_city)
            ).all()
            return tickets
        finally:
            db.close()