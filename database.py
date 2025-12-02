from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import urllib.parse

# Настройка параметров подключения
params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=MAQSAT\\SQLEXPRESS;"  # Ваш сервер
    "DATABASE=KursWork2;"         # Ваша БД
    "Trusted_Connection=yes;"
)

# Добавляем charset для поддержки кириллицы
DATABASE_URL = f"mssql+pyodbc:///?odbc_connect={params}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()