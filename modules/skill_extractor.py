
import re


# SKILLS DATABASE

SKILL_DATABASE = {
    "Programming Languages": [
        "Python",
        "Java",
        "C++",
        "C#",
        "JavaScript",
        "PHP",
        "R"
    ],

    "Web Development": [
        "HTML",
        "CSS",
        "React",
        "Angular",
        "Node.js",
        "Django",
        "Flask",
        "Bootstrap",
        "FastAPI",
        "Streamlit"
    ],

    "Database": [
        "SQL",
        "MySQL",
        "MongoDB",
        "PostgreSQL",
        "Oracle"
    ],

    "Data Science & AI": [
        "Machine Learning",
        "Deep Learning",
        "NLP",
        "Artificial Intelligence",
        "Data Analysis",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "TensorFlow",
        "PyTorch",
        "Power BI",
        "Excel",
        "OpenCV",
        "Keras",
        "Data Visualization"
    ],

    "Tools & Platforms": [
        "Git",
        "GitHub",
        "Docker",
        "AWS",
        "Azure",
        "Linux",
        "VS Code"
    ],

    "Professional Skills": [
        "Communication",
        "Leadership",
        "Teamwork",
        "Problem Solving",
        "Project Management"
    ]
}


# TEXT CLEANING

def clean_text(text):
    """Convert text into lowercase for consistent skill matching."""

    return str(text or "").lower()


# SKILL EXTRACTION BY CATEGORY

def extract_skills(text):
    """
    Extract skills from resume text.

    Returns:
        Dictionary containing skill categories and detected skills.
    """

    text = clean_text(text)

    extracted_skills = {}

    for category, skills in SKILL_DATABASE.items():

        matched_skills = []

        for skill in skills:

            pattern = (
                r"(?<![a-zA-Z0-9])"
                + re.escape(skill.lower())
                + r"(?![a-zA-Z0-9])"
            )

            if re.search(pattern, text):
                matched_skills.append(skill)

        if matched_skills:
            extracted_skills[category] = matched_skills

    return extracted_skills


# FLAT SKILL EXTRACTION

def extract_flat_skills(text):
    """
    Return all detected skills in a single sorted list.
    """

    grouped_skills = extract_skills(text)

    all_skills = []

    for skills in grouped_skills.values():
        all_skills.extend(skills)

    return sorted(set(all_skills))
