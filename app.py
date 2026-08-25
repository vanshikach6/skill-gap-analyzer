from flask import Flask, render_template, request
import sqlite3
from datetime import datetime

app = Flask(__name__)


# =========================================================
# CAREER SKILL DATA
# =========================================================

careers = {

    "Full Stack Developer": [
        "HTML",
        "CSS",
        "JavaScript",
        "React",
        "Node.js",
        "SQL"
    ],

    "Data Analyst": [
        "Python",
        "SQL",
        "Excel",
        "Pandas",
        "Statistics",
        "Power BI"
    ],

    "Software Tester": [
        "Manual Testing",
        "Selenium",
        "SQL",
        "API Testing",
        "Python"
    ]

}


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_db_connection():

    connection = sqlite3.connect("skill_gap.db")

    connection.row_factory = sqlite3.Row

    return connection


# =========================================================
# CREATE DATABASE
# =========================================================

def create_database():

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS analyses (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            career TEXT NOT NULL,

            student_skills TEXT,

            matching_skills TEXT,

            missing_skills TEXT,

            readiness INTEGER,

            created_at TEXT

        )
    """)

    connection.commit()

    connection.close()


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================================
# SKILLS
# =========================================================

@app.route("/skills")
def skills():

    return render_template("skills.html")


# =========================================================
# ANALYZE
# =========================================================

@app.route("/analyze", methods=["POST"])
def analyze():

    student_skills = request.form.getlist("skills")

    career = request.form.get("career")

    required_skills = careers[career]

    matching_skills = []

    missing_skills = []


    for skill in required_skills:

        if skill in student_skills:

            matching_skills.append(skill)

        else:

            missing_skills.append(skill)


    total_skills = len(required_skills)

    readiness = (
        len(matching_skills) /
        total_skills
    ) * 100

    readiness = round(readiness)


    # =====================================================
    # SAVE ANALYSIS
    # =====================================================

    connection = get_db_connection()

    connection.execute(
        """
        INSERT INTO analyses
        (
            career,
            student_skills,
            matching_skills,
            missing_skills,
            readiness,
            created_at
        )

        VALUES (?, ?, ?, ?, ?, ?)
        """,

        (
            career,
            ", ".join(student_skills),
            ", ".join(matching_skills),
            ", ".join(missing_skills),
            readiness,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )
    )

    connection.commit()

    connection.close()


    return render_template(
        "result.html",

        career=career,

        matching_skills=matching_skills,

        missing_skills=missing_skills,

        readiness=readiness
    )


# =========================================================
# HISTORY
# =========================================================

@app.route("/history")
def history():

    connection = get_db_connection()

    analyses = connection.execute(
        """
        SELECT *
        FROM analyses
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "history.html",
        analyses=analyses
    )


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    connection = get_db_connection()


    # -----------------------------------------------------
    # Total analyses
    # -----------------------------------------------------

    total_result = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM analyses
        """
    ).fetchone()

    total_analyses = total_result["total"]


    # -----------------------------------------------------
    # Average readiness
    # -----------------------------------------------------

    average_result = connection.execute(
        """
        SELECT AVG(readiness) AS average
        FROM analyses
        """
    ).fetchone()

    average_readiness = average_result["average"]


    if average_readiness is None:

        average_readiness = 0

    else:

        average_readiness = round(
            average_readiness
        )


    # -----------------------------------------------------
    # Best readiness
    # -----------------------------------------------------

    best_result = connection.execute(
        """
        SELECT MAX(readiness) AS best
        FROM analyses
        """
    ).fetchone()

    best_readiness = best_result["best"]


    if best_readiness is None:

        best_readiness = 0


    # -----------------------------------------------------
    # Latest analysis
    # -----------------------------------------------------

    latest_analysis = connection.execute(
        """
        SELECT *
        FROM analyses
        ORDER BY id DESC
        LIMIT 1
        """
    ).fetchone()


    # -----------------------------------------------------
    # Career statistics
    # -----------------------------------------------------

    career_stats = connection.execute(
        """
        SELECT
            career,
            COUNT(*) AS attempts,
            ROUND(AVG(readiness)) AS average_readiness,
            MAX(readiness) AS best_readiness

        FROM analyses

        GROUP BY career

        ORDER BY average_readiness DESC
        """
    ).fetchall()


    # -----------------------------------------------------
    # Recent analyses
    # -----------------------------------------------------

    recent_analyses = connection.execute(
        """
        SELECT *
        FROM analyses
        ORDER BY id DESC
        LIMIT 5
        """
    ).fetchall()


    connection.close()


    return render_template(
        "dashboard.html",

        total_analyses=total_analyses,

        average_readiness=average_readiness,

        best_readiness=best_readiness,

        latest_analysis=latest_analysis,

        career_stats=career_stats,

        recent_analyses=recent_analyses
    )


# =========================================================
# START APPLICATION
# =========================================================

if __name__ == "__main__":

    create_database()

    app.run(debug=True)