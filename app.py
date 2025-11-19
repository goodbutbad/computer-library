from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from models import db  
import os

# контроллеры
from controllers.auth_controller import auth
from controllers.home_controller import home_index
from controllers.admin_controller import admin_books_create, admin_books_store, admin_books_index, books_delete, admin_books_edit, admin_books_update, bookings_index, booking_approve, booking_reject, booking_return
from controllers.profile_controller import profile
from controllers.book_controller import book_show, books_index
from controllers.booking_controller import booking_store, booking_cancel
from controllers.search_controller import search

app = Flask(__name__)
app.secret_key = 'my_secret_key'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(BASE_DIR, "database.db")

app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
migrate = Migrate(app, db)

app.register_blueprint(auth)


app.add_url_rule("/", view_func=home_index, methods=["GET"])
app.add_url_rule("/profile", view_func=profile, methods=["GET"])
app.add_url_rule("/search", view_func=search, methods=["GET"], endpoint="search")
app.add_url_rule("/books", view_func=books_index, methods=["GET"])
app.add_url_rule("/books/<int:id>", view_func=book_show, methods=["GET"])

app.add_url_rule(
    "/books/<int:book_id>/booking/store",
    view_func=booking_store,
    methods=["POST"],
    endpoint="booking_store"
)

# POST для отмены брони (Laravel-style destroy(Book $book))
app.add_url_rule(
    "/books/<int:book_id>/booking/cancel",
    view_func=booking_cancel,
    methods=["POST"],
    endpoint="booking_cancel"
)


app.add_url_rule("/admin/books/", view_func=admin_books_index, methods=["GET"], endpoint="admin_books_index")
app.add_url_rule("/admin/books/create", view_func=admin_books_create, methods=["GET"])
app.add_url_rule("/admin/books/create", view_func=admin_books_store, methods=["POST"])
app.add_url_rule("/admin/books/edit/<int:book_id>", view_func=admin_books_edit, methods=["GET"])
app.add_url_rule("/admin/books/edit/<int:book_id>", view_func=admin_books_update, methods=["POST"])
app.add_url_rule("/admin/books/delete/<int:book_id>", view_func=books_delete, methods=["POST"])

app.add_url_rule("/admin/bookings/", view_func=bookings_index, methods=["GET"])
app.add_url_rule("/admin/bookings/<int:booking_id>/approve", view_func=booking_approve, methods=["POST"])
app.add_url_rule("/admin/bookings/<int:booking_id>/reject", view_func=booking_reject, methods=["POST"])
app.add_url_rule("/admin/bookings/<int:booking_id>/return", view_func=booking_return, methods=["POST"])

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403


if __name__ == '__main__':
    app.run(debug=True)
