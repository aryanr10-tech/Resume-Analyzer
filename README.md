# AI Resume Analyzer & Job Recommender

An AI-powered web application that analyzes resumes, extracts skills, compares resumes with job descriptions, identifies skill gaps, and recommends suitable job roles.

## Project Overview

The AI Resume Analyzer & Job Recommender helps users understand their resume strengths and identify areas for improvement. Users can upload their resume in PDF format, analyze their skills, compare their profile with a job description, and receive relevant job role recommendations.

## Features

- **Resume Upload:** Upload resumes in PDF format.
- **Text Extraction:** Extract resume content using PyMuPDF.
- **Skill Extraction:** Identify technical and professional skills from resumes.
- **Resume Matching:** Compare resumes with job descriptions.
- **Similarity Score:** Calculate matching scores using TF-IDF and Sentence-BERT.
- **Skill Gap Analysis:** Display matched and missing skills.
- **Job Recommendations:** Suggest suitable job roles based on resume content.
- **Dataset Analysis:** Analyze resume profiles and skill trends.
- **PDF Report Generation:** Generate downloadable resume analysis reports.

## Technologies Used

- Python
- Streamlit
- Pandas
- Scikit-learn
- Sentence Transformers
- PyMuPDF
- ReportLab

## Methodology

The application follows these steps:

1. User uploads a PDF resume.
2. Resume text is extracted using PyMuPDF.
3. Skills are identified using skill extraction techniques.
4. The user provides a job description.
5. TF-IDF and Sentence-BERT calculate text similarity.
6. The application identifies matched and missing skills.
7. Suitable job roles are recommended.
8. A downloadable PDF analysis report is generated.

## Project Structure

```text
AI_Resume_Job_Recommender/
│
├── app.py
├── modules/
│   ├── job_matcher.py
│   ├── skill_extractor.py
│   ├── job_recommender.py
│   └── model_evaluation.py
│
├── data/
│   └── resume-score-details/
│
├── requirements.txt
└── README.md
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/aryanr10-tech/Resume-Analyzer.git
```

**2. Navigate to the project directory**

```bash
cd Resume-Analyzer
```

**3. Create a virtual environment**

```bash
python -m venv venv
```

**4. Activate the virtual environment**

Windows:

```bash
venv\Scripts\activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

**6. Run the application**

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Matching Techniques

- **Bag of Words:** Measures word frequency.
- **TF-IDF:** Measures the importance of words.
- **Sentence-BERT:** Captures semantic similarity between resume and job description.

The final matching score uses a weighted combination of TF-IDF (40%) and Sentence-BERT (60%).

## Future Enhancements

- Live job vacancy integration.
- Advanced AI-based resume feedback.
- Personalized career roadmaps.
- Improved skill extraction.
- Resume improvement suggestions.

## Author

**Aryan**

GitHub: https://github.com/aryanr10-tech

---

*This project is developed for educational purposes. Resume similarity scores are indicative and do not represent hiring probability.*
