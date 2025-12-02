from database import SessionLocal
from models import Schedule, City, Route, Train
from sqlalchemy.orm import joinedload
from datetime import date, datetime
import traceback

class ScheduleService:

    @staticmethod
    def filter_schedules(departure_city_id: int | None, arrival_city_id: int | None, search_date: date | None):
        db = SessionLocal()
        try:
            query = db.query(Schedule).options(
                joinedload(Schedule.route).joinedload(Route.departure_city),
                joinedload(Schedule.route).joinedload(Route.arrival_city),
                joinedload(Schedule.train).joinedload(Train.train_type)
            ).order_by(Schedule.departure_time)

            if departure_city_id:
                query = query.filter(Schedule.route.has(Route.departure_city_id == departure_city_id))
            if arrival_city_id:
                query = query.filter(Schedule.route.has(Route.arrival_city_id == arrival_city_id))

            return query.all()
        except Exception:
            traceback.print_exc()
            return []
        finally:
            db.close()

    @staticmethod
    def get_all_trains():
        db = SessionLocal()
        try: return db.query(Train).all()
        finally: db.close()

    @staticmethod
    def get_all_routes():
        db = SessionLocal()
        try:
            return db.query(Route).options(joinedload(Route.departure_city), joinedload(Route.arrival_city)).all()
        finally: db.close()

    @staticmethod
    def create_schedule(train_id, route_id, dep_time, arr_time, platform):
        db = SessionLocal()
        try:
            new_schedule = Schedule(
                train_id=train_id, route_id=route_id,
                departure_time=dep_time, arrival_time=arr_time,
                platform_number=platform
            )
            db.add(new_schedule)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            print(f"Ошибка: {e}")
            return False
        finally: db.close()

    # --- НОВЫЙ МЕТОД: ОБНОВЛЕНИЕ РЕЙСА ---
    @staticmethod
    def update_schedule(schedule_id, train_id, route_id, dep_time, arr_time, platform):
        db = SessionLocal()
        try:
            schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
            if schedule:
                schedule.train_id = train_id
                schedule.route_id = route_id
                schedule.departure_time = dep_time
                schedule.arrival_time = arr_time
                schedule.platform_number = platform
                db.commit()
                return True
            return False
        except Exception as e:
            db.rollback()
            print(f"Ошибка обновления: {e}")
            return False
        finally:
            db.close()