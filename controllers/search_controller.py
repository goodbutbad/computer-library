from flask import render_template, request
from models.books import Book
from sqlalchemy import func

def search():
    query = request.args.get('q', '').strip()
    
    if not query:
        books = Book.query.all()
    else:
        search_lower = f"%{query.lower()}%"
        books = Book.query.filter(
             func.lower(Book.title).like(search_lower) |
             func.lower(Book.author).like(search_lower) |
             func.lower(Book.genre).like(search_lower) |
             func.lower(Book.country).like(search_lower)
        ).all()
    
    return render_template("search.html", books=books, query=query)