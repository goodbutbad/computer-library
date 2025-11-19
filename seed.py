from app import app
from models import db
from models.users import User

with app.app_context():
    admin = User.query.filter_by(username="admin").first()

    if admin:
        print("Обновляем существующего админа...")

        admin.email = "admin@gmail.com"
        admin.set_password("12345678")
        admin.role = "admin"

        db.session.commit()
        print("Админ обновлён!")

    else:
        print("Создаём нового админа...")

        admin = User(
            first_name="Admin",
            last_name="Admin",
            username="admin",
            email="admin@gmail.com",
            role="admin"
        )
        admin.set_password("12345678")

        db.session.add(admin)
        db.session.commit()
        print("Админ создан!")
