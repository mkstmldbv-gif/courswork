import hashlib
from database import SessionLocal
from models import User


# 1. Функция хеширования (Такая же, как в вашем user_service.py)
def hash_password_simple(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def create_initial_users():
    db = SessionLocal()
    try:
        # --- СОЗДАЕМ АДМИНА ---
        admin_login = "admin"
        admin_pass = "admin123"  # Пароль для входа

        # Проверяем, нет ли уже такого
        if not db.query(User).filter(User.username == admin_login).first():
            admin = User(
                username=admin_login,
                password_hash=hash_password_simple(admin_pass),  # ХЕШИРУЕМ!
                role="Admin"
            )
            db.add(admin)
            print(f"Пользователь {admin_login} создан! Пароль: {admin_pass}")
        else:
            print(f"Пользователь {admin_login} уже существует.")

        # --- СОЗДАЕМ ОБЫЧНОГО ЮЗЕРА ---
        user_login = "client"
        user_pass = "12345"  # Пароль для входа

        if not db.query(User).filter(User.username == user_login).first():
            client = User(
                username=user_login,
                password_hash=hash_password_simple(user_pass),  # ХЕШИРУЕМ!
                role="User"
            )
            db.add(client)
            print(f"Пользователь {user_login} создан! Пароль: {user_pass}")
        else:
            print(f"Пользователь {user_login} уже существует.")

        db.commit()
        print("База данных обновлена успешно.")

    except Exception as e:
        db.rollback()
        print(f"Ошибка: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    create_initial_users()