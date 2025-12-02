# user_service.py

from models import User
from database import SessionLocal
import hashlib # Убедитесь, что hashlib импортирован, если функция здесь

# Функция хеширования должна быть доступна для app.py
def hash_password_simple(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

class UserService:

    # Теперь этот метод ПРИНИМАЕТ ХЕШ, а не чистый пароль
    @staticmethod
    def authenticate(username: str, password_hash: str) -> User | None:
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.username == username).first()

            if user:
                # Сравниваем хеш, который пришел из app.py, с хешем в БД
                if user.password_hash == password_hash:
                    return user
            return None
        except Exception as e:
            # Если здесь происходит ошибка, значит, проблема в подключении
            print(f"Ошибка при аутентификации в БД: {e}")
            return None
        finally:
            db.close()