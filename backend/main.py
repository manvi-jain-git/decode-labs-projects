import io
import os
import re
import tempfile
from typing import List

import fitz
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from docx import Document
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="AI Resume Analyzer", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SKILL_KEYWORDS = [
    "python", "java", "javascript", "react", "node", "fastapi", "flask", "django",
    "sql", "mysql", "postgresql", "mongodb", "aws", "azure", "docker", "kubernetes",
    "machine learning", "deep learning", "pandas", "numpy", "scikit-learn", "pytorch",
    "tensorflow", "nlp", "computer vision", "tableau", "power bi", "excel", "git",
    "linux", "rest api", "microservices", "ci/cd", "pytest", "data analysis"
]

JOB_ROLE_HINTS = [
    ("python", "Machine Learning Engineer"),
    ("react", "Frontend Developer"),
    ("java", "Backend Developer"),
    ("sql", "Data Engineer"),
    ("aws", "Cloud Engineer"),
    ("machine learning", "AI Engineer"),
    ("data analysis", "Data Analyst"),
]

STOPWORDS = {
    "the", "and", "for", "with", "your", "this", "that", "have", "will", "from", "into",
    "about", "using", "experience", "skills", "resume", "job", "role", "developer", "engineer",
    "team", "work", "working", "build", "building", "strong", "good", "excellent"
}


def read_pdf(path: str) -> str:
    doc = fitz.open(path)
    text = "\n".join(page.get_text() for page in doc)
    doc.close()
    return text


def read_docx(path: str) -> str:
    document = Document(path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text)


def extract_resume_details(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    name = ""
    for line in lines[:10]:
        candidate = re.sub(r"\s+", " ", line).strip()
        if len(candidate.split()) <= 4 and not re.search(r"[@0-9]", candidate) and not candidate.lower().startswith(("education", "experience", "skills", "projects", "certifications")):
            name = candidate
            break

    email = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone = re.search(r"\+?\d[\d\s().-]{7,}\d", text)

    detected_skills = []
    for skill in SKILL_KEYWORDS:
        if skill.lower() in text.lower():
            detected_skills.append(skill)

    education = []
    for line in lines:
        lowered = line.lower()
        if any(keyword in lowered for keyword in ["bachelor", "master", "phd", "university", "college", "school", "degree", "diploma"]):
            education.append(line)

    experience = []
    for line in lines:
        lowered = line.lower()
        if any(keyword in lowered for keyword in ["developer", "engineer", "analyst", "intern", "manager", "lead", "consultant"]) and any(char.isdigit() for char in line):
            experience.append(line)

    projects = []
    for line in lines:
        lowered = line.lower()
        if "project" in lowered or "built" in lowered or "developed" in lowered:
            projects.append(line)

    certifications = []
    for line in lines:
        lowered = line.lower()
        if "certification" in lowered or "certified" in lowered or "aws" in lowered or "azure" in lowered:
            certifications.append(line)

    return {
        "name": name,
        "contact": {
            "email": email.group(0) if email else "Not detected",
            "phone": phone.group(0) if phone else "Not detected"
        },
        "skills": detected_skills,
        "education": education[:6],
        "experience": experience[:6],
        "projects": projects[:6],
        "certifications": certifications[:6],
        "summary": text[:800]
    }


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = [token for token in text.split() if token not in STOPWORDS and len(token) > 2]
    return " ".join(tokens)


def extract_job_keywords(job_description: str) -> List[str]:
    normalized = normalize_text(job_description)
    tokens = [token for token in normalized.split() if token not in STOPWORDS]
    return [token for token in tokens if token in [skill.lower() for skill in SKILL_KEYWORDS]]


def build_analysis(resume_data: dict, job_description: str) -> dict:
    resume_text = normalize_text(resume_data["summary"])
    job_text = normalize_text(job_description)

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    vectors = vectorizer.fit_transform([resume_text, job_text])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    match_percentage = round(max(0, min(100, similarity * 100)))

    job_skills = extract_job_keywords(job_description)
    resume_skills = [skill.lower() for skill in resume_data["skills"]]
    matching_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]

    keyword_candidates = []
    for token in re.split(r"[^a-z0-9]+", job_description.lower()):
        if len(token) >= 4 and token not in STOPWORDS and token not in resume_text:
            keyword_candidates.append(token)
    keyword_candidates = list(dict.fromkeys(keyword_candidates))[:8]

    ats_score = round(min(100, max(40, match_percentage + (len(matching_skills) * 5) - (len(missing_skills) * 3))))
    summary = (
        f"{resume_data['name'] or 'Candidate'} shows strong alignment with the role, with "
        f"{len(matching_skills)} matching skills and {len(missing_skills)} gaps to address."
    )

    suggestions = []
    if missing_skills:
        suggestions.append(f"Add evidence for {', '.join(missing_skills[:3])} to strengthen your profile.")
    if match_percentage < 70:
        suggestions.append("Tailor the resume summary and project bullet points to emphasize the job's core keywords.")
    suggestions.append("Use measurable impact statements for your projects and internships to improve ATS visibility.")

    recommended_roles = []
    for skill, role in JOB_ROLE_HINTS:
        if skill in resume_skills or skill in job_skills:
            recommended_roles.append({"role": role, "match": min(99, max(60, match_percentage - (len(missing_skills) * 2) + 10))})
    if not recommended_roles:
        recommended_roles.append({"role": "General Software Engineer", "match": max(60, match_percentage - 5)})

    roadmap = []
    for skill in missing_skills[:4]:
        roadmap.append({
            "skill": skill.title(),
            "focus": f"Practice {skill.title()} through a mini-project or certification within 2 weeks.",
            "duration": "2 weeks"
        })
    if not roadmap:
        roadmap.append({
            "skill": "Resume tailoring",
            "focus": "Refine the summary and keyword density to align with the target role.",
            "duration": "1 week"
        })

    return {
        "match_percentage": match_percentage,
        "ats_score": ats_score,
        "summary": summary,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "keyword_analysis": keyword_candidates,
        "resume_details": resume_data,
        "suggestions": suggestions,
        "recommended_roles": recommended_roles[:3],
        "roadmap": roadmap,
    }


def create_pdf_report(analysis: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Heading1"], fontSize=18, leading=24, textColor=colors.HexColor("#0f766e"))
    heading_style = ParagraphStyle("Heading", parent=styles["Heading2"], fontSize=12, leading=16, textColor=colors.HexColor("#1e293b"))
    body_style = styles["BodyText"]

    story = []
    story.append(Paragraph("AI Resume Analyzer Report", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"Match Percentage: {analysis['match_percentage']}%", heading_style))
    story.append(Paragraph(f"ATS Score: {analysis['ats_score']}", body_style))
    story.append(Paragraph(f"Summary: {analysis['summary']}", body_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Matching Skills", heading_style))
    story.append(ListFlowable([ListItem(Paragraph(skill, body_style)) for skill in analysis["matching_skills"]], bulletType="bullet"))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Missing Skills", heading_style))
    story.append(ListFlowable([ListItem(Paragraph(skill, body_style)) for skill in analysis["missing_skills"]], bulletType="bullet"))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Suggestions", heading_style))
    story.append(ListFlowable([ListItem(Paragraph(item, body_style)) for item in analysis["suggestions"]], bulletType="bullet"))

    doc.build(story)
    return buffer.getvalue()


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.post("/analyze")
def analyze_resume(file: UploadFile = File(...), job_description: str = Form(...)) -> dict:
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Please provide a job description")

    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename or "")[-1]) as temp_file:
        temp_path = temp_file.name
        temp_file.write(file.file.read())

    try:
        if file.filename.lower().endswith(".pdf"):
            text = read_pdf(temp_path)
        elif file.filename.lower().endswith(".docx"):
            text = read_docx(temp_path)
        else:
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

        resume_data = extract_resume_details(text)
        analysis = build_analysis(resume_data, job_description)
        return analysis
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/download-report")
def download_report(payload: dict):
    try:
        report_bytes = create_pdf_report(payload)
        return StreamingResponse(io.BytesIO(report_bytes), media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=resume-analysis.pdf"})
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc
