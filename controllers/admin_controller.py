from flask import render_template, request, redirect, url_for
from models.books import Book
from models.bookings import Booking
from models import db
from middleware.roles import role_required
import os


@role_required("admin")
def admin_books_index():
    books = Book.query.all()
    return render_template("admin/books_index.html", books=books)

@role_required("admin")
def admin_books_create():
    return render_template("admin/books_create.html")

@role_required("admin")
def admin_books_store():
    title = request.form.get("title")
    author = request.form.get("author")
    genre = request.form.get("genre")
    year = request.form.get("year")
    description = request.form.get("description")
    total_copies = request.form.get("total_copies")
    available_copies = request.form.get("available_copies")
    country = request.form.get("country")

     # Просто URL картинки
    cover_image = request.form.get("cover_image")
 

    book = Book(
        title=title,
        author=author,
        genre=genre,
        year=year,
        description=description,
        total_copies=total_copies,
        available_copies=available_copies,
        country=country,
        cover_image=cover_image 
    )

    db.session.add(book)
    db.session.commit()

    return redirect(url_for("admin_books_index"))

@role_required("admin")
def admin_books_edit(book_id):
    book = Book.query.get_or_404(book_id)
    return render_template("admin/books_edit.html", book=book)


@role_required("admin")
def admin_books_update(book_id):
    book = Book.query.get_or_404(book_id)

    book.title = request.form.get("title")
    book.author = request.form.get("author")
    book.genre = request.form.get("genre")
    book.year = request.form.get("year")
    book.description = request.form.get("description")
    book.total_copies = request.form.get("total_copies")
    book.available_copies = request.form.get("available_copies")
    book.country = request.form.get("country")
    book.cover_image = request.form.get("cover_image")  # просто URL

    db.session.commit()

    return redirect(url_for("admin_books_index"))

@role_required("admin")
def books_delete(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    return redirect(url_for("admin_books_index"))


@role_required("admin")
def bookings_index():
    bookings = Booking.query.order_by(Booking.id.desc()).all()

    # Одобренные бронирования (которые можно вернуть)
    approved_bookings = Booking.query.filter_by(status="approved").order_by(Booking.id.desc()).all()

    return render_template(
        "admin/bookings_index.html",
        bookings=bookings,
        approved_bookings=approved_bookings
    )


@role_required("admin")
def booking_approve(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    # Если уже обработана — просто вернуться
    if booking.status in ["approved", "rejected"]:
        return redirect(url_for("bookings_index"))

    # Проверяем наличие экземпляров
    book = Book.query.get(booking.book_id)

    if book.available_copies <= 0:
        # Нет экземпляров → отклоняем
        booking.status = "rejected"
        db.session.commit()
        return redirect(url_for("bookings_index"))

    # Одобряем
    booking.status = "approved"

    db.session.commit()
    return redirect(url_for("bookings_index"))


@role_required("admin")
def booking_reject(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    if booking.status in ["approved", "pending"]:
        # Если была одобрена — возвращаем экземпляр
        if booking.status == "approved":
            book = Book.query.get(booking.book_id)
            book.available_copies += 1

        booking.status = "rejected"

        db.session.commit()

    return redirect(url_for("bookings_index"))

@role_required("admin")
def booking_return(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    # Возвращать можно только одобренные книги
    if booking.status != "approved":
        return redirect(url_for("bookings_index"))

    book = Book.query.get(booking.book_id)

    # При возврате книги увеличиваем количество доступных
    book.available_copies += 1

    booking.status = "returned"

    db.session.commit()

    return redirect(url_for("bookings_index"))
