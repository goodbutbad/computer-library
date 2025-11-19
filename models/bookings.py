from . import db
from datetime import datetime

class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    
    status = db.Column(db.String(50), nullable=False, default="pending")
    start_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.Date, nullable=True)
    
    # Опционально: связи к родительским моделям
    user = db.relationship("User", backref=db.backref("bookings", lazy=True))
    book = db.relationship("Book", backref=db.backref("bookings", lazy=True))
