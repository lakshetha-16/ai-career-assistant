from flask import Flask, render_template, request
from pypdf import PdfReader
import google.generativeai as genai
from config import GEMINI_API_KEY
import os

skills_db = [
    "Python", "Java", "SQL", "Power BI", "Excel",
    "Machine Learning", "Data Science",
    "Artificial Intelligence", "Git",
    "HTML", "CSS", "JavaScript"
]

app = Flask(__name__)

# Gemini Setup
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["resume"]
    job_description = request.form.get("job_description", "")

    if not file:
        return "No file uploaded"

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    # Extract PDF text
    reader = PdfReader(filepath)

    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""

    # ---------------- SKILLS ----------------
    skill_keywords = [
        "Python","Java","SQL","Power BI","Machine Learning",
        "Data Science","Artificial Intelligence","MongoDB",
        "Excel","Tableau","Flask","Git","HTML","CSS","JavaScript"
    ]

    skills = []
    for skill in skill_keywords:
        if skill.lower() in text.lower():
            skills.append(skill)

    # ---------------- RESUME SCORE ----------------
    score = 50 + len(skills) * 5
    if "project" in text.lower():
        score += 10
    if "certification" in text.lower():
        score += 10
    score = min(score, 100)

    # ---------------- ATS SCORE ----------------
    ats_score = 0
    if "@" in text: ats_score += 20
    if len(skills) >= 3: ats_score += 20
    if "project" in text.lower(): ats_score += 20
    if "education" in text.lower(): ats_score += 20
    if "internship" in text.lower(): ats_score += 20

    # ---------------- JOB MATCH (FIXED) ----------------
    jd_skills = []

    for skill in skills_db:
        if skill.lower() in job_description.lower():
            jd_skills.append(skill)

    matched_skills = list(set(skills).intersection(set(jd_skills)))

    missing_skills = list(set(jd_skills) - set(skills))
    
    if len(jd_skills) > 0:
        match_score = int((len(matched_skills) / len(jd_skills)) * 100)
    else:
        match_score = 0

    # ---------------- SUGGESTIONS ----------------
    suggestions = []

    if "linkedin" not in text.lower():
        suggestions.append("Add LinkedIn Profile")
    if "github" not in text.lower():
        suggestions.append("Add GitHub Profile")
    if "internship" not in text.lower():
        suggestions.append("Add Internship Experience")
    if "certification" not in text.lower():
        suggestions.append("Add Certifications")
    if len(skills) < 5:
        suggestions.append("Add More Technical Skills")

    # ---------------- ROLES ----------------
    roles = []

    if "python" in text.lower():
        roles.append("Python Developer")
    if "data science" in text.lower():
        roles.append("Data Analyst")
    if "ai" in text.lower():
        roles.append("AI Engineer")
    if "flask" in text.lower():
        roles.append("Backend Developer")

    if not roles:
        roles.append("Software Developer")

    # ---------------- AI FEEDBACK ----------------
    try:
        prompt = f"""
        Analyze this resume:

        Strengths, weaknesses, improvements, career guidance.

        Resume:
        {text}
        """

        response = model.generate_content(prompt)
        ai_feedback = response.text

    except Exception:

        feedback = []

        feedback.append("STRENGTHS")
        feedback.append("✔ Resume analyzed using rule-based system")

        feedback.append("\nAREAS TO IMPROVE")

        if "internship" not in text.lower():
            feedback.append("✘ Add internship experience")
        if "github" not in text.lower():
            feedback.append("✘ Add GitHub profile")
        if "linkedin" not in text.lower():
            feedback.append("✘ Add LinkedIn profile")

        feedback.append("\nRECOMMENDATIONS")
        feedback.append("➜ Build more projects")
        feedback.append("➜ Practice DSA")
        feedback.append("➜ Learn SQL")

        ai_feedback = "\n".join(feedback)

    return render_template(
        "result.html",
        score=score,
        ats_score=ats_score,
        match_score=match_score,
        skills=skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        roles=roles,
        suggestions=suggestions,
        ai_feedback=ai_feedback,
        text=text
    )


if __name__ == "__main__":
    app.run(debug=True)