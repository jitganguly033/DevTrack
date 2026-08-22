from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime
import subprocess
import sys
import tempfile
import os
import time

app = Flask(__name__)

DB = "devtrack.db"


# DATABASE

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_db()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            solved_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            tech TEXT NOT NULL,
            progress INTEGER DEFAULT 0,
            status TEXT DEFAULT 'In Progress',
            github TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hours REAL NOT NULL,
            session_date TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            target INTEGER NOT NULL,
            current INTEGER DEFAULT 0,
            deadline TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS snippets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            language TEXT NOT NULL,
            code TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """)

    conn.commit()

    # DSA PROBLEMS

    if conn.execute(
        "SELECT COUNT(*) FROM problems"
    ).fetchone()[0] == 0:

        sample = [
            ("Two Sum", "Arrays", "Easy"),
            ("Binary Search", "Searching", "Easy"),
            ("Valid Parentheses", "Stack", "Easy"),
            ("Merge Intervals", "Arrays", "Medium"),
            ("Longest Substring", "Strings", "Medium"),
            ("Number of Islands", "Graphs", "Medium"),
            ("LRU Cache", "Design", "Hard")
        ]

        for title, topic, difficulty in sample:

            conn.execute(
                """
                INSERT INTO problems
                (title, topic, difficulty, solved_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    title,
                    topic,
                    difficulty,
                    datetime.now().strftime("%Y-%m-%d")
                )
            )

    # PROJECTS

    if conn.execute(
        "SELECT COUNT(*) FROM projects"
    ).fetchone()[0] == 0:

        projects = [
            ("Portfolio Website", "HTML, CSS, Python", 70, "Completed", ""),
            ("DevTrack", "Python, Flask, SQLite, HTML, CSS", 85, "In Progress", ""),
            ("Google Virtual Assistant", "Python, Python, Speech Recognition, AI", 100, "In Progress", ""),
        ]

        for p in projects:

            conn.execute(
                """
                INSERT INTO projects
                (name, tech, progress, status, github)
                VALUES (?, ?, ?, ?, ?)
                """,
                p
            )

    # CODING SESSIONS

    if conn.execute(
        "SELECT COUNT(*) FROM sessions"
    ).fetchone()[0] == 0:

        sessions = [
            (2.0, "Mon"),
            (3.5, "Tue"),
            (1.5, "Wed"),
            (4.0, "Thu"),
            (2.5, "Fri"),
            (3.0, "Sat"),
            (1.0, "Sun")
        ]

        for hours, day in sessions:

            conn.execute(
                """
                INSERT INTO sessions
                (hours, session_date)
                VALUES (?, ?)
                """,
                (hours, day)
            )

    # GOALS

    if conn.execute(
        "SELECT COUNT(*) FROM goals"
    ).fetchone()[0] == 0:

        conn.execute(
            """
            INSERT INTO goals
            (title, target, current, deadline)
            VALUES (?, ?, ?, ?)
            """,
            (
                "Solve 200 DSA Problems",
                200,
                128,
                "2026-09-30"
            )
        )

    conn.commit()
    conn.close()

# DASHBOARD

@app.route("/")
def dashboard():

    conn = get_db()

    problems = conn.execute(
        "SELECT * FROM problems ORDER BY id DESC"
    ).fetchall()

    projects = conn.execute(
        "SELECT * FROM projects ORDER BY id DESC"
    ).fetchall()

    sessions = conn.execute(
        "SELECT * FROM sessions ORDER BY id"
    ).fetchall()

    goals = conn.execute(
        "SELECT * FROM goals ORDER BY id DESC"
    ).fetchall()

    snippets = conn.execute(
        "SELECT * FROM snippets ORDER BY id DESC"
    ).fetchall()

    total_hours = conn.execute(
        "SELECT COALESCE(SUM(hours), 0) FROM sessions"
    ).fetchone()[0]

    conn.close()

    stats = {
        "problems": len(problems),
        "hours": round(total_hours, 1),
        "skills": 76,
        "streak": 12
    }

    return render_template(
        "index.html",
        problems=problems,
        projects=projects,
        sessions=sessions,
        goals=goals,
        snippets=snippets,
        stats=stats
    )

# ADD PROBLEM

@app.route("/add-problem", methods=["POST"])
def add_problem():

    title = request.form.get(
        "title", ""
    ).strip()

    topic = request.form.get(
        "topic", ""
    ).strip()

    difficulty = request.form.get(
        "difficulty",
        "Easy"
    )

    if title and topic:

        conn = get_db()

        conn.execute(
            """
            INSERT INTO problems
            (title, topic, difficulty, solved_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                title,
                topic,
                difficulty,
                datetime.now().strftime("%Y-%m-%d")
            )
        )

        conn.commit()
        conn.close()

    return redirect_home()


# ADD PROJECT

@app.route("/add-project", methods=["POST"])
def add_project():

    name = request.form.get(
        "name", ""
    ).strip()

    tech = request.form.get(
        "tech", ""
    ).strip()

    try:

        progress = int(
            request.form.get(
                "progress",
                0
            ) or 0
        )

    except ValueError:

        progress = 0

    progress = max(
        0,
        min(progress, 100)
    )

    status = request.form.get(
        "status",
        "In Progress"
    )

    github = request.form.get(
        "github",
        ""
    ).strip()

    if name and tech:

        conn = get_db()

        conn.execute(
            """
            INSERT INTO projects
            (name, tech, progress, status, github)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                tech,
                progress,
                status,
                github
            )
        )

        conn.commit()
        conn.close()

    return redirect_home()


# ADD SESSION

@app.route("/add-session", methods=["POST"])
def add_session():

    try:

        hours = float(
            request.form.get(
                "hours",
                0
            ) or 0
        )

    except ValueError:

        hours = 0

    session_date = request.form.get(
        "session_date",
        datetime.now().strftime("%Y-%m-%d")
    )

    if hours > 0:

        conn = get_db()

        conn.execute(
            """
            INSERT INTO sessions
            (hours, session_date)
            VALUES (?, ?)
            """,
            (
                hours,
                session_date
            )
        )

        conn.commit()
        conn.close()

    return redirect_home()

# SAVE SNIPPET

@app.route("/save-snippet", methods=["POST"])
def save_snippet():

    data = request.get_json(
        silent=True
    ) or {}

    name = str(
        data.get(
            "name",
            ""
        )
    ).strip()

    language = str(
        data.get(
            "language",
            "Python"
        )
    ).strip()

    code = str(
        data.get(
            "code",
            ""
        )
    )

    if not name:
        name = "Untitled Snippet"

    if not code.strip():

        return jsonify({
            "error": "Code is empty."
        }), 400

    conn = get_db()

    conn.execute(
        """
        INSERT INTO snippets
        (name, language, code, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (
            name,
            language,
            code,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        )
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Snippet saved successfully."
    })


# GET SNIPPET

@app.route("/snippet/<int:snippet_id>")
def get_snippet(snippet_id):

    conn = get_db()

    snippet = conn.execute(
        """
        SELECT *
        FROM snippets
        WHERE id = ?
        """,
        (snippet_id,)
    ).fetchone()

    conn.close()

    if not snippet:

        return jsonify({
            "error": "Snippet not found."
        }), 404

    return jsonify(dict(snippet))


# RUN PYTHON CODE

@app.route("/run-code", methods=["POST"])
def run_code():

    data = request.get_json(
        silent=True
    ) or {}

    code = str(
        data.get(
            "code",
            ""
        )
    )

    user_input = str(
        data.get(
            "input",
            ""
        )
    )

    if not code.strip():

        return jsonify({
            "status": "error",
            "output": "Code is empty."
        }), 400

    # Lightweight safety filter
    blocked = [
        "import os",
        "from os",
        "import subprocess",
        "from subprocess",
        "import socket",
        "from socket",
        "import requests",
        "from requests",
        "open(",
        "__import__(",
        "eval(",
        "exec(",
        "compile("
    ]

    lower_code = code.lower()

    found = [
        item
        for item in blocked
        if item.lower() in lower_code
    ]

    if found:

        return jsonify({
            "status": "blocked",
            "output":
                "Execution blocked for safety.\n"
                "Detected restricted operation: "
                + found[0]
        })

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as temp:

            temp.write(code)
            temp_path = temp.name

        start = time.perf_counter()

        result = subprocess.run(
            [
                sys.executable,
                temp_path
            ],
            input=user_input,
            capture_output=True,
            text=True,
            timeout=3,
            cwd=tempfile.gettempdir()
        )

        elapsed = time.perf_counter() - start

        elapsed_ms = round(
            elapsed * 1000,
            2
        )

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()

        if result.returncode == 0:

            output = stdout

            if not output:

                output = (
                    "Program finished successfully "
                    "with no printed output."
                )

            return jsonify({
                "status": "success",
                "output": output,
                "execution_time": elapsed_ms
            })

        return jsonify({
            "status": "error",
            "output":
                stderr or "Program exited with an error.",
            "execution_time": elapsed_ms
        })

    except subprocess.TimeoutExpired:

        return jsonify({
            "status": "timeout",
            "output":
                "Execution stopped: time limit exceeded (3 seconds)."
        })

    except Exception as exc:

        return jsonify({
            "status": "error",
            "output":
                "Execution error: " + str(exc)
        })

    finally:

        if temp_path and os.path.exists(temp_path):

            try:
                os.remove(temp_path)

            except OSError:
                pass


# ANALYTICS

@app.route("/api/analytics")
def analytics():

    conn = get_db()

    difficulty = conn.execute(
        """
        SELECT difficulty, COUNT(*) AS count
        FROM problems
        GROUP BY difficulty
        """
    ).fetchall()

    topics = conn.execute(
        """
        SELECT topic, COUNT(*) AS count
        FROM problems
        GROUP BY topic
        ORDER BY count DESC
        """
    ).fetchall()

    conn.close()

    return jsonify({
        "difficulty": [
            dict(row)
            for row in difficulty
        ],
        "topics": [
            dict(row)
            for row in topics
        ]
    })


# REDIRECT

def redirect_home():

    from flask import redirect, url_for

    return redirect(
        url_for("dashboard")
    )

# RUN APP

if __name__ == "__main__":

    init_db()

    app.run(
        debug=True
    )