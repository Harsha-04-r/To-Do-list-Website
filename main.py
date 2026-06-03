from flask import Flask, render_template, redirect, url_for, request
from datetime import datetime
from extensions import db
from models import Task
from sqlalchemy import case

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    sort = request.args.get('sort', 'date')
    category = request.args.get('category', 'all')

    query = Task.query

    # FILTER
    if category != "all":
        query = query.filter(Task.category == category)

    # SORT
    if sort == "priority":
        query = query.order_by(
            case(
                (Task.priority == "high", 1),
                (Task.priority == "medium", 2),
                (Task.priority == "low", 3),))
    elif sort == "category":
        query = query.order_by(
            case(
                (Task.category == "study", 1),
                (Task.category == "work", 2),
                (Task.category == "personal", 3),
                (Task.category == "relationship", 4),
                (Task.category == "chores", 5),))
    else:
        query = query.order_by(Task.due_date)

    tasks = query.all()

    today = datetime.now().strftime("%Y-%m-%d")

    return render_template(
        'index.html',tasks=tasks, sort=sort, category=category, today=today)

@app.route('/add', methods=['POST'])
def add():
    title = request.form.get("title")
    priority = request.form.get("priority")
    category = request.form.get("category")
    due_date_str = request.form.get("due_date")
    due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()

    task = Task(title=title, priority=priority, category=category, due_date=due_date)
    db.session.add(task)
    db.session.commit()
    return redirect(url_for('home'))

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    task = Task.query.get_or_404(id)
    if request.method == "POST":
        task.title = request.form.get("title")
        task.priority = request.form.get("priority")
        task.category = request.form.get("category")
        due_date_str = request.form.get("due_date")
        task.due_date = datetime.strptime(due_date_str,"%Y-%m-%d").date()
        db.session.commit()
        return redirect(url_for("home"))

    return render_template("edit.html", task=task)


@app.route('/complete/<int:id>', methods=['POST'])
def complete(id):
    task = Task.query.get_or_404(id)
    task.completed = True
    db.session.commit()
    return redirect(url_for('home'))

@app.route('/incomplete/<int:id>',methods=['POST'])
def incomplete(id):
    task = Task.query.get_or_404(id)
    task.completed = False
    db.session.commit()
    return redirect(url_for('home'))


@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
