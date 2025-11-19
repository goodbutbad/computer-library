from flask import render_template
from models.books import Book

def home_index():
    books = Book.query.all()
    return render_template("home.html", books=books)