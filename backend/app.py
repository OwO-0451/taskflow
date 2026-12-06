# учебная версия API: CRUD задач
from pathlib import Path
from flask import Flask, jsonify, request
from models import Project, Task, Comment, db
from auth import auth_bp, bcrypt
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler(),
    ],
)

app = Flask(__name__)
app.logger.info("TaskFlow started")

basedir = Path(__file__).resolve().parent
instance_dir = basedir / 'instance'
instance_dir.mkdir(exist_ok=True)
db_path = instance_dir / 'taskflow.db'
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
bcrypt.init_app(app)
app.register_blueprint(auth_bp)

ALLOWED_STATUSES = {"open", "in_progress", "done"}


def task_to_dict(task):
    return {
        "id": task.id,
        "title": task.title,
        "status": task.status,
        "project_id": task.project_id,
    }


def error(message, status):
    return jsonify({"error": message}), status


def init_database():
    with app.app_context():
        db.create_all()
        script = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        connection = db.engine.raw_connection()
        try:
            connection.executescript(script)
            connection.commit()
        finally:
            connection.close()


init_database()


@app.get("/tasks")
def get_tasks():
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([task_to_dict(task) for task in tasks])


@app.get("/tasks/<int:task_id>")
def get_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return error("task not found", 404)
    return jsonify(task_to_dict(task))


@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True)
    if not data or not isinstance(data.get("title"), str):
        return error("title is required", 400)

    title = data["title"].strip()
    status = data.get("status", "open")
    project_id = data.get("project_id")

    if not title:
        return error("title is required", 400)
    if status not in ALLOWED_STATUSES:
        return error("invalid status", 400)
    if project_id is None or db.session.get(Project, project_id) is None:
        return error("project not found", 400)

    task = Task(title=title, status=status, project_id=project_id)
    db.session.add(task)
    db.session.commit()
    return jsonify(task_to_dict(task)), 201


@app.put("/tasks/<int:task_id>")
def update_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return error("task not found", 404)

    data = request.get_json(silent=True)
    if not data:
        return error("JSON body is required", 400)

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return error("title must not be empty", 400)
        task.title = data["title"].strip()

    if "status" in data:
        if data["status"] not in ALLOWED_STATUSES:
            return error("invalid status", 400)
        task.status = data["status"]

    if "project_id" in data:
        if db.session.get(Project, data["project_id"]) is None:
            return error("project not found", 400)
        task.project_id = data["project_id"]

    db.session.commit()
    return jsonify(task_to_dict(task))


@app.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return error("task not found", 404)

    db.session.delete(task)
    db.session.commit()
    return "", 204


@app.post("/projects")
def create_project():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    if not name:
        return error("name is required", 400)
    project = Project(name=name)
    db.session.add(project)
    db.session.commit()
    return jsonify({"id": project.id, "name": project.name}), 201


@app.get("/projects/<int:project_id>/tasks")
def project_tasks(project_id):
    project = db.session.get(Project, project_id)
    if project is None:
        return error("project not found", 404)
    return jsonify([task_to_dict(task) for task in project.tasks])


@app.post("/tasks/<int:task_id>/comments")
def add_comment(task_id):
    task = db.session.get(Task, task_id)
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if task is None:
        return error("task not found", 404)
    if not text:
        return error("text is required", 400)
    comment = Comment(text=text, task_id=task_id)
    db.session.add(comment)
    db.session.commit()
    return jsonify({"id": comment.id, "text": comment.text}), 201


@app.get("/tasks/<int:task_id>/comments")
def get_comments(task_id):
    task = db.session.get(Task, task_id)
    if task is None:
        return error("task not found", 404)
    return jsonify([{"id": c.id, "text": c.text} for c in task.comments])


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "not found"}), 404


@app.errorhandler(500)
def server_error(error):
    app.logger.exception("Unhandled server error")
    return jsonify({"error": "internal server error"}), 500


if __name__ == "__main__":
    app.run(debug=True)
