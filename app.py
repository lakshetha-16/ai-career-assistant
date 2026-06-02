from flask import Flask, render_template, request
from pypdf import PdfReader
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["resume"]

    if not file:
        return "No file uploaded"

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    reader = PdfReader(filepath)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    # ----------------------------
    # Skill Detection
    # ----------------------------

    skill_keywords = [
        "Python",
        "Java",
        "SQL",
        "Power BI",
        "Machine Learning",
        "Data Science",
        "Artificial Intelligence",
        "MongoDB",
        "Excel",
        "Tableau",
        "Jupyter Notebook"
    ]

    skills = []

    for skill in skill_keywords:
        if skill.lower() in text.lower():
            skills.append(skill)

    # ----------------------------
    # Resume Score
    # ----------------------------

    score = 50

    score += len(skills) * 5

    if "project" in text.lower():
        score += 10

    if "certification" in text.lower():
        score += 10

    if score > 100:
        score = 100

    # ----------------------------
    # Suggestions
    # ----------------------------

    suggestions = []

    if "sql" not in text.lower():
        suggestions.append("Add SQL Skill")

    if "linkedin" not in text.lower():
        suggestions.append("Add LinkedIn Profile")

    if "internship" not in text.lower():
        suggestions.append("Add Internship Experience")

    if "machine learning" not in text.lower():
        suggestions.append("Add Machine Learning Projects")

    # ----------------------------
    # Recommended Roles
    # ----------------------------

    roles = []

    if "python" in text.lower():
        roles.append("Python Developer")

    if "data science" in text.lower():
        roles.append("Data Analyst")

    if "artificial intelligence" in text.lower():
        roles.append("AI Engineer")

    if len(roles) == 0:
        roles.append("Software Developer")

    return render_template(
        "result.html",
        score=score,
        skills=skills,
        roles=roles,
        suggestions=suggestions,
        text=text
    )


if __name__ == "__main__":
    app.run(debug=True)