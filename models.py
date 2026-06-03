from extensions import db

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    priority = db.Column(db.String(50))
    due_date = db.Column(db.Date)
    category = db.Column(db.String(50))
    completed = db.Column(db.Boolean, default=False)
