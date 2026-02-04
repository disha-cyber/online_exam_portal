from flask import Flask, render_template, request, redirect, session, url_for, abort
import pandas as pd
import random, time, os
from datetime import datetime, time as dtime

app = Flask(__name__)
app.secret_key = "exam_secret_key"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

QUESTIONS_PER_PAPER = 60
EXAM_DURATION = 60 * 60  # 1 hour

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        users = pd.read_excel(os.path.join(DATA_DIR, "users.xlsx"))

        valid = (
            (users["username"].astype(str) == username) &
            (users["password"].astype(str) == password)
        ).any()

        if valid:
            session.clear()
            session["user"] = username
            session["completed"] = []
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    df = pd.read_excel(os.path.join(DATA_DIR, "admin_config.xlsx"))
    now = datetime.now().time()
    schedule = []

    for _, r in df.iterrows():
        start = r.start_time if isinstance(r.start_time, dtime) else datetime.strptime(str(r.start_time), "%H:%M:%S").time()
        end = r.end_time if isinstance(r.end_time, dtime) else datetime.strptime(str(r.end_time), "%H:%M:%S").time()

        schedule.append({
            "paper": r.paper,
            "active": start <= now <= end,
            "done": r.paper in session.get("completed", [])
        })

    return render_template("dashboard.html", schedule=schedule, user=session["user"])


# ---------------- START EXAM ----------------
@app.route("/start/<paper>")
def start_exam(paper):
    if "user" not in session:
        return redirect("/")

    # Enforce order A → B → C
    order = ["A", "B", "C"]
    idx = order.index(paper)
    if any(p not in session["completed"] for p in order[:idx]):
        abort(403)

    # Check schedule
    df = pd.read_excel(os.path.join(DATA_DIR, "admin_config.xlsx"))
    row = df[df["paper"] == paper].iloc[0]

    now = datetime.now().time()
    start = row.start_time if isinstance(row.start_time, dtime) else datetime.strptime(str(row.start_time), "%H:%M:%S").time()
    end = row.end_time if isinstance(row.end_time, dtime) else datetime.strptime(str(row.end_time), "%H:%M:%S").time()

    if not (start <= now <= end):
        abort(403)

    dfq = pd.read_excel(os.path.join(DATA_DIR, f"paper_{paper}.xlsx"))
    questions = dfq.sample(QUESTIONS_PER_PAPER).to_dict("records")

    session["paper"] = paper
    session["questions"] = questions
    session["answers"] = {}
    session["review"] = {}
    session["start_ts"] = time.time()

    return redirect("/exam/0")


# ---------------- EXAM ----------------
@app.route("/exam/<int:qno>", methods=["GET", "POST"])
def exam(qno):
    if "questions" not in session:
        return redirect("/dashboard")

    elapsed = int(time.time() - session["start_ts"])
    remaining = EXAM_DURATION - elapsed

    if remaining <= 0:
        return redirect("/result")

    questions = session["questions"]
    total = len(questions)

    if request.method == "POST":
        ans = request.form.get("option")
        if ans:
            session["answers"][str(qno)] = ans

        session["review"][str(qno)] = request.form.get("review") == "on"

        nav = request.form.get("nav")
        if nav == "next" and qno + 1 < total:
            return redirect(f"/exam/{qno+1}")
        if nav == "prev" and qno > 0:
            return redirect(f"/exam/{qno-1}")

        return redirect("/result")

    return render_template(
        "exam.html",
        question=questions[qno],
        qno=qno,
        total=total,
        remaining_time=remaining,
        saved_answer=session["answers"].get(str(qno)),
        mark_review=session["review"].get(str(qno), False),
        palette=list(range(total))
    )


# ---------------- RESULT ----------------
@app.route("/result")
def result():
    questions = session.get("questions", [])
    answers = session.get("answers", {})
    score = 0

    for i, q in enumerate(questions):
        if answers.get(str(i)) == q["answer"]:
            score += 1

    session["completed"].append(session["paper"])

    return render_template("result.html", score=score, total=len(questions))


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run()
