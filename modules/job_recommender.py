
from modules.job_matcher import match_resume_with_job


# Sample job database
JOB_DATABASE = [
    {
        "title": "Python Developer",
        "company": "Tech Solutions",
        "description": """
        We are looking for a Python Developer with knowledge of
        Python, Django, Flask, FastAPI, SQL, MySQL, REST APIs,
        Git and problem solving.
        """
    },
    {
        "title": "Data Analyst",
        "company": "Data Insights",
        "description": """
        Looking for a Data Analyst skilled in Python, SQL,
        Excel, Pandas, NumPy, Power BI, data visualization,
        statistics and Matplotlib.
        """
    },
    {
        "title": "Machine Learning Engineer",
        "company": "AI Innovations",
        "description": """
        Required skills include Python, Machine Learning,
        Deep Learning, TensorFlow, PyTorch, Scikit-learn,
        Pandas, NumPy and model development.
        """
    },
    {
        "title": "Frontend Developer",
        "company": "Web Creators",
        "description": """
        Candidate should know HTML, CSS, JavaScript,
        React, Bootstrap, responsive design and Git.
        """
    },
    {
        "title": "Backend Developer",
        "company": "Cloud Systems",
        "description": """
        Required skills include Python, Java, SQL,
        PostgreSQL, MongoDB, FastAPI, Django, REST APIs,
        backend development and Docker.
        """
    },
    {
        "title": "AI Engineer",
        "company": "Future AI Labs",
        "description": """
        Knowledge of Artificial Intelligence, Python,
        Machine Learning, Deep Learning, NLP, TensorFlow,
        PyTorch and Generative AI is required.
        """
    }
]


def recommend_jobs(resume_text, jobs=None):
    """
    Rank jobs according to resume and job-description similarity.
    """

    if not resume_text or not resume_text.strip():
        return []

    jobs = jobs if jobs is not None else JOB_DATABASE

    recommendations = []

    for job in jobs:
        result = match_resume_with_job(
            resume_text,
            job["description"]
        )

        recommendations.append({
            "title": job["title"],
            "company": job["company"],
            "match_score": result["match_score"],
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"],
            "description": job["description"]
        })

    recommendations.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )

    return recommendations
