from pypdf import PdfReader



ROLE_SKILLS = {
    "python developer": [
        "python", "django", "flask", "sql", "git", "api", "oop"
    ],
    "frontend developer": [
        "html", "css", "javascript", "react", "bootstrap", "ui", "responsive"
    ],
    "data analyst": [
        "python", "sql", "excel", "pandas", "numpy", "power bi", "tableau"
    ],
    "full stack developer": [
        "html", "css", "javascript", "python", "django", "sql", "api", "git"
    ],
    "ai/ml engineer": ["python", "sql", "numpy", "pandas", "statistics", "linear algebra", "machine learning", "scikit-learn", "deep learning", "pytorch", "nlp", "computer vision", "generative ai", "docker", "git"]
        }
def extract_text_from_pdf(pdf_path):
    text = ""
    reader = PdfReader(pdf_path)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_skills(text, target_role):
    ROLE_SKILLS = {
        "python developer": ["python", "django", "flask", "sql", "api", "git"],
        "frontend developer": ["html", "css", "javascript", "react", "bootstrap"],
        "data analyst": ["python", "sql", "excel", "pandas", "numpy", "power bi"],
        "full stack developer": ["html", "css", "javascript", "python", "django", "sql"],
        "software developer" : ["python", "data structures", "algorithms", "oop", "git", "sql", "rest api", "debugging","unit testing"],
        "ai/ml engineer": ["python", "sql", "numpy", "pandas", "statistics", "linear algebra", "machine learning", "scikit-learn", "deep learning", "pytorch", "nlp", "computer vision", "generative ai", "docker", "git"]
    }

    skills = ROLE_SKILLS.get(target_role.lower(), [])

    text = text.lower()

    found = []
    missing = []

    for skill in skills:
        if skill in text:
            found.append(skill)
        else:
            missing.append(skill)

    score = int((len(found) / len(skills)) * 100) if skills else 0

    return found, missing, score