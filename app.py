from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# App and Database Configuration
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


#  Database Model
class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(200), nullable=False)
    done = db.Column(db.Boolean, default=False)
    deadline = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<Todo {self.id}: {self.task}>'


# Routes
@app.route('/todos', methods=['GET', 'POST'])
def todos():
    if request.method == 'POST':
        task_content = request.form['task_content']
        deadline_str = request.form['task_deadline']
        
        deadline_obj = None
        if deadline_str:
            deadline_obj = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')

        new_task = Todo(task=task_content, deadline=deadline_obj)
        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect(url_for('todos'))
        except:
            return 'There was an issue adding your task'
    else:
        all_todos = Todo.query.all()
        return render_template('todos.html', items=all_todos)



@app.route('/update/<int:task_id>')
def update(task_id):
    task_to_update = Todo.query.get_or_404(task_id)
    task_to_update.done = not task_to_update.done
    try:
        db.session.commit()
    except:
        return 'There was an issue updating your task'
    return redirect(url_for('todos'))


@app.route('/delete/<int:task_id>')
def delete(task_id):
    task_to_delete = Todo.query.get_or_404(task_id)
    try:
        db.session.delete(task_to_delete)
        db.session.commit()
    except:
        return 'There was an issue deleting that task'
    # The redirect is outside the try block
    return redirect(url_for('todos'))

@app.route('/')
def index():
    return redirect(url_for('todos'))

