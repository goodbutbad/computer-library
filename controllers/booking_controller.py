# controllers/booking_controller.py
from flask import request, redirect, url_for, session, flash, abort
from models import db
from models.bookings import Booking
from models.books import Book
from datetime import datetime, date, timedelta
from middleware.auth import auth_required
@auth_required
def booking_store(book_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth_login"))

    book = Book.query.get_or_404(book_id)

    if book.available_copies <= 0:
        flash("К сожалению, все копии этой книги уже забронированы.", "warning")
        return redirect(url_for("book_show", id=book_id))

    start_date_str = request.form.get("start_date")
    end_date_str = request.form.get("end_date")

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date() if start_date_str else date.today()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date() if end_date_str else start_date + timedelta(days=7)
    except Exception:
        flash("Неверный формат даты.", "danger")
        return redirect(url_for("book_show", id=book_id))

    try:
        existing = Booking.query.filter_by(user_id=user_id, book_id=book_id)\
                                .filter(Booking.status.in_(["pending", "approved"])).first()
        if existing:
            flash("Вы уже забронировали эту книгу.", "danger")
            return redirect(url_for("book_show", id=book_id))

        # создаём бронирование и сразу резервируем копию
        new_booking = Booking(
            user_id=user_id,
            book_id=book_id,
            status="pending",
            start_date=start_date,
            end_date=end_date
        )
        book.available_copies -= 1  # резервируем копию сразу

        db.session.add(new_booking)
        db.session.commit()
        flash("Книга успешно забронирована! Статус: В ожидании.", "success")

    except Exception as e:
        db.session.rollback()
        flash(f"Не удалось забронировать книгу: {e}", "danger")

    return redirect(url_for("book_show", id=book_id))


@auth_required
def booking_cancel(book_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("auth_login"))

    booking = Booking.query.filter_by(user_id=user_id, book_id=book_id)\
                           .filter(Booking.status.in_(["pending", "approved"])).first()
    if not booking:
        flash("У вас нет активного бронирования этой книги.", "warning")
        return redirect(url_for("book_show", id=book_id))

    try:
        # возвращаем копию только если бронирование было pending или approved
        book = Book.query.get(book_id)
        if booking.status in ["pending", "approved"]:
            book.available_copies += 1

        db.session.delete(booking)
        db.session.commit()
        flash("Бронирование успешно отменено.", "success")

    except Exception as e:
        db.session.rollback()
        flash(f"Не удалось отменить бронирование: {e}", "danger")

    return redirect(url_for("book_show", id=book_id))
