# ИМПОРТИРУЕМ NVARCHAR и Unicode
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, DECIMAL, Unicode
from sqlalchemy.orm import relationship
from database import Base


# -----------------
# 1. СПРАВОЧНИКИ
# -----------------

class City(Base):
    __tablename__ = "Cities"
    __table_args__ = {'schema': 'dbo'}
    id = Column("CityID", Integer, primary_key=True)
    # Используем Unicode для поддержки русского
    name = Column("CityName", Unicode(100), nullable=False)


class TrainType(Base):
    __tablename__ = "TrainTypes"
    __table_args__ = {'schema': 'dbo'}
    id = Column("TrainTypeID", Integer, primary_key=True)
    type_name = Column("TypeName", Unicode(100), nullable=False)


class User(Base):
    __tablename__ = "Users"
    __table_args__ = {'schema': 'dbo'}
    id = Column("UserID", Integer, primary_key=True)
    username = Column("Username", String(100), nullable=False)
    password_hash = Column("PasswordHash", String(255), nullable=False)
    role = Column("Role", String(50), nullable=False)


# -----------------
# 2. ОСНОВНЫЕ ТАБЛИЦЫ
# -----------------

class Train(Base):
    __tablename__ = "Trains"
    __table_args__ = {'schema': 'dbo'}
    id = Column("TrainID", Integer, primary_key=True)
    train_number = Column("TrainNumber", String(50), nullable=False)
    train_type_id = Column("TrainTypeID", Integer, ForeignKey('dbo.TrainTypes.TrainTypeID'), nullable=False)

    train_type = relationship("TrainType")


class Route(Base):
    __tablename__ = "Routes"
    __table_args__ = {'schema': 'dbo'}
    id = Column("RouteID", Integer, primary_key=True)
    departure_city_id = Column("DepartureCityID", Integer, ForeignKey('dbo.Cities.CityID'), nullable=False)
    arrival_city_id = Column("ArrivalCityID", Integer, ForeignKey('dbo.Cities.CityID'), nullable=False)

    distance = Column("Distance", DECIMAL(10, 2), nullable=True)

    departure_city = relationship("City", foreign_keys=[departure_city_id])
    arrival_city = relationship("City", foreign_keys=[arrival_city_id])


class Schedule(Base):
    __tablename__ = "Schedules"
    __table_args__ = {'schema': 'dbo'}
    id = Column("ScheduleID", Integer, primary_key=True)
    train_id = Column("TrainID", Integer, ForeignKey('dbo.Trains.TrainID'), nullable=False)
    route_id = Column("RouteID", Integer, ForeignKey('dbo.Routes.RouteID'), nullable=False)
    departure_time = Column("DepartureTime", DateTime, nullable=False)
    arrival_time = Column("ArrivalTime", DateTime, nullable=False)
    platform_number = Column("PlatformNumber", String(50), nullable=True)

    train = relationship("Train")
    route = relationship("Route")


class Passenger(Base):
    __tablename__ = "Passengers"
    __table_args__ = {'schema': 'dbo'}
    id = Column("PassengerID", Integer, primary_key=True)

    # ВАЖНО: Unicode вместо String
    first_name = Column("FirstName", Unicode(100), nullable=False)
    last_name = Column("LastName", Unicode(100), nullable=False)

    passport_number = Column("PassportData", String(50), nullable=False)


class Ticket(Base):
    __tablename__ = "Tickets"
    __table_args__ = {'schema': 'dbo'}
    id = Column("TicketID", Integer, primary_key=True)
    schedule_id = Column("ScheduleID", Integer, ForeignKey('dbo.Schedules.ScheduleID'), nullable=False)
    passenger_id = Column("PassengerID", Integer, ForeignKey('dbo.Passengers.PassengerID'), nullable=False)

    carriage_number = Column("CarriageNumber", Integer, nullable=False)
    seat_number = Column("SeatNumber", String(10), nullable=False)
    price = Column("Price", DECIMAL(10, 2), nullable=False)

    passenger = relationship("Passenger")
    schedule = relationship("Schedule")