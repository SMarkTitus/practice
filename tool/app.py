from flask import Flask, render_template, redirect, request, url_for, flash
import json
import os
from datetime import datetime, timedelta
import random

app = Flask(__name__)
app.secret_key = "your_secret_key"  # Needed for flash messages

DATA_FILE = "task_history.json"

# Load saved data
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

# Save data
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Ensure today's tasks exist
def ensure_today(data):
    today = datetime.now().strftime("%Y-%m-%d")
    if today not in data:
        data[today] = {}
        save_data(data)
    return today

@app.route("/", methods=["GET"])
def index():
    data = load_data()
    today = ensure_today(data)

    tasks_today = data[today]
    completed_count = sum(1 for done in tasks_today.values() if done)
    total_count = len(tasks_today)

    return render_template(
        "index.html",
        date=today,
        tasks=tasks_today,
        completed=completed_count,
        total=total_count,
        not_completed=total_count - completed_count
    )

@app.route("/add", methods=["POST"])
def add_task():
    task_name = request.form.get("task")
    if not task_name:
        return redirect("/")
    data = load_data()
    today = ensure_today(data)
    if task_name not in data[today]:
        data[today][task_name] = False
        save_data(data)
    return redirect("/")

@app.route("/toggle/<path:task_name>")
def toggle_task(task_name):
    data = load_data()
    today = ensure_today(data)
    if task_name in data[today]:
        data[today][task_name] = not data[today][task_name]
        save_data(data)

        # 🎌 Random Japanese-style motivational quotes (only when task is completed)
        if data[today][task_name]:
            quotes = [
                "🌸 Even the longest journey begins with a single step.",
                "🗻 Perseverance is strength. – Japanese Proverb",
                "🎐 Fall seven times and stand up eight.",
                "🌅 The day you decide to do it is your lucky day.",
                "🍵 A gem cannot be polished without friction."
            ]
            flash(random.choice(quotes))

    return redirect("/")

@app.route("/delete/<path:task_name>")
def delete_task(task_name):
    data = load_data()
    today = ensure_today(data)
    if task_name in data[today]:
        del data[today][task_name]
        save_data(data)
    return redirect("/")

@app.route("/report")
def weekly_report():
    data = load_data()
    today = datetime.now().date()
    week_ago = today - timedelta(days=6)

    report = []
    total_completed = 0
    total_tasks = 0

    for i in range(7):
        day = (week_ago + timedelta(days=i)).strftime("%Y-%m-%d")
        if day in data and data[day]:
            completed = sum(1 for done in data[day].values() if done)
            total = len(data[day])
        else:
            completed = 0
            total = 0

        report.append({"date": day, "completed": completed, "total": total})
        total_completed += completed
        total_tasks += total

    weekly_completed = total_completed
    weekly_not_completed = total_tasks - total_completed
    weekly_percent = round((weekly_completed / total_tasks * 100), 0) if total_tasks > 0 else 0

    return render_template(
        "report.html",
        report=report,
        weekly_completed=weekly_completed,
        weekly_not_completed=weekly_not_completed,
        weekly_percent=weekly_percent
    )

if __name__ == "__main__":
    app.run(debug=True)
