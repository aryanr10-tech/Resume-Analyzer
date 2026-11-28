
import re
from functools import lru_cache

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer


# SKILLS DATABASE

SKILLS = [
    "python", "java", "c++", "c#", "sql",
    "machine learning", "deep learning", "nlp",
    "tensorflow", "pytorch", "keras", "scikit-learn",
    "pandas", "numpy", "data analysis", "data visualization",
    "excel", "power bi", "tableau",
    "html", "css", "javascript", "react",
    "flask", "fastapi", "streamlit", "django",
    "git", "github", "docker", "aws", "azure",
    "mongodb", "mysql", "postgresql", "opencv",
    "spacy", "transformers",
    "communication", "problem solving"
]


# TEXT PREPROCESSING

def preprocess_text(text):
    text = str(text or "").lower()
    text = re.sub(r"[^a-z0-9+#.]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# SKILL EXTRACTION

def extract_skills(text):
    cleaned_text = preprocess_text(text)
    found_skills = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, cleaned_text):
            found_skills.append(skill)

    return sorted(set(found_skills))


# COMMON COSINE SIMILARITY FUNCTION

def calculate_vector_similarity(vectorizer, resume, job_description):

    texts = [
        preprocess_text(resume),
        preprocess_text(job_description)
    ]

    if not all(texts):
        return 0.0

    try:
        vectors = vectorizer.fit_transform(texts)

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return float(similarity)

    except ValueError:
        return 0.0


# BAG OF WORDS SIMILARITY

def calculate_bow_similarity(resume, job_description):

    vectorizer = CountVectorizer(
        stop_words="english"
    )

    return calculate_vector_similarity(
        vectorizer,
        resume,
        job_description
    )


# TF-IDF SIMILARITY

def calculate_tfidf_similarity(resume, job_description):

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    return calculate_vector_similarity(
        vectorizer,
        resume,
        job_description
    )


# LOAD SENTENCE-BERT MODEL

@lru_cache(maxsize=1)
def load_sentence_model():

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    return model


# SEMANTIC SIMILARITY

def calculate_semantic_similarity(resume, job_description):

    if not str(resume).strip() or not str(job_description).strip():
        return 0.0

    model = load_sentence_model()

    embeddings = model.encode(
        [resume, job_description],
        convert_to_numpy=True
    )

    similarity = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]

    return float(max(0.0, min(1.0, similarity)))


# MAIN RESUME-JOB MATCHING FUNCTION

def match_resume_with_job(resume_text, job_description):

    if not str(resume_text).strip():
        raise ValueError("Resume text is empty.")

    if not str(job_description).strip():
        raise ValueError("Job description is empty.")

    # Extract skills
    resume_skills = extract_skills(resume_text)

    required_skills = extract_skills(job_description)

    # Find matched and missing skills
    matched_skills = sorted(
        set(resume_skills) & set(required_skills)
    )

    missing_skills = sorted(
        set(required_skills) - set(resume_skills)
    )

    # Calculate similarity scores
    bow_score = calculate_bow_similarity(
        resume_text,
        job_description
    )

    tfidf_score = calculate_tfidf_similarity(
        resume_text,
        job_description
    )

    semantic_score = calculate_semantic_similarity(
        resume_text,
        job_description
    )

    # Combined score
    final_score = (
        0.4 * tfidf_score +
        0.6 * semantic_score
    ) * 100

    # Return results
    return {
        "match_score": round(float(final_score), 2),

        "bow_score": round(bow_score * 100, 2),

        "tfidf_score": round(tfidf_score * 100, 2),

        "semantic_score": round(semantic_score * 100, 2),

        "resume_skills": resume_skills,

        "required_skills": required_skills,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills
    }
