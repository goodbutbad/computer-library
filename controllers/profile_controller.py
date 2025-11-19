from flask import Blueprint, render_template, session, redirect, url_for
from models.users import User
from models.bookings import Booking
from models.books import Book

def profile():
    user_id = session.get('user_id')

    if not user_id:
        return redirect(url_for('auth_login'))

    user = User.query.get(user_id)

    if not user:
        return "Пользователь не найден", 404

    # Загружаем историю бронирований
    bookings = Booking.query.filter_by(user_id=user_id)\
                            .order_by(Booking.id.desc()).all()

    return render_template('profile.html', user=user, bookings=bookings)
