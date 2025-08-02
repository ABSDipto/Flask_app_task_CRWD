# Imports
from flask import Flask, request, render_template, redirect, url_for, flash
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# My_app
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = 'your-secret-key-here'  # Needed for flash messages

# Initialize extensions
db = SQLAlchemy(app)
Scss(app, static_dir='static', asset_dir='assets')

# Data Class ~ Row of data
class MyTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    complete = db.Column(db.Integer, default=0)
    created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f'<Task {self.id}>'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        task_content = request.form['content']
        if not task_content:
            flash('Task content cannot be empty!', 'error')
        else:
            new_task = MyTask(content=task_content)
            try:
                db.session.add(new_task)
                db.session.commit()
                flash('Task added successfully!', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error adding task: {e}', 'error')
        return redirect(url_for('index'))
    
    tasks = MyTask.query.order_by(MyTask.created).all()
    return render_template('index.html', tasks=tasks)

@app.route('/delete/<int:id>')
def delete(id: int):
    delete_task = MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        flash('Task deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting task: {e}', 'error')
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id: int):
    task = MyTask.query.get_or_404(id)
    if request.method == 'POST':
        task.content = request.form['content']
        try:
            db.session.commit()
            flash('Task updated successfully!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating task: {e}', 'error')
    return render_template('edit.html', task=task)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)