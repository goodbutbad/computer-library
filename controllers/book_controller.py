from flask import render_template, session
from models.books import Book
from models.bookings import Booking


def books_index():
    books = Book.query.order_by(Book.id.desc()).all()
    return render_template("books.html", books=books)
def book_show(id):
    book = Book.query.get(id)

    user_id = session.get("user_id")

    booking = None
    if user_id:
        booking = Booking.query.filter_by(
            user_id=user_id,
            book_id=id
        ).order_by(Booking.id.desc()).first()

    return render_template("show.html", book=book, booking=booking)
