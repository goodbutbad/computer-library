from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models.users import User
from models import db

auth = Blueprint("auth", __name__)

# ---------- REGISTER ----------
@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        first_name = request.form["first_name"]
        last_name = request.form["last_name"]
        username = request.form["username"]
        email = request.form["email"]
        password_hash = request.form["password"]

        # Проверка существует ли
        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("Пользователь уже существует!", "danger")
            return redirect(url_for("auth.register"))


        user = User(
            first_name=first_name,
            last_name=last_name,
            username=username,
            email=email,
            password_hash=generate_password_hash(password_hash),
        )

        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        session["username"] = user.username
        session["role"] = user.role


        flash("Успешная регистрация! Можете войти.", "success")
        return redirect(url_for("home_index"))

    return render_template("register.html")


# ---------- LOGIN ----------
@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password_hash = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password_hash):
            flash("Неверный email или пароль", "danger")
            return redirect(url_for("auth.login"))

        # Если всё ок
        session["user_id"] = user.id
        session["username"] = user.username  # можно убрать, если не нужен
        session["role"] = user.role

        flash("Вы успешно вошли!", "success")
        return redirect(url_for("home_index"))

    # GET запрос
    return render_template("login.html")



# ---------- LOGOUT ----------
@auth.route("/logout")
def logout():
    session.clear()
    flash("Вы вышли из аккаунта", "info")
    return redirect(url_for("home_index"))
