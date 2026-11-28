
====================================================
       AI RESUME ANALYZER & JOB RECOMMENDER
====================================================

1. PROJECT INTRODUCTION

AI Resume Analyzer & Job Recommender is a Python-based
application that analyzes resumes and compares them with
job descriptions using Natural Language Processing (NLP).

The system extracts skills, calculates text similarity,
identifies skill gaps and provides resume improvement
suggestions.

2. OBJECTIVES

- Analyze resumes in PDF format.
- Extract relevant technical and professional skills.
- Compare resumes with job descriptions.
- Calculate similarity using NLP techniques.
- Identify matched and missing skills.
- Generate resume improvement suggestions.
- Analyze resume dataset information.

3. KEY FEATURES

- PDF Resume Upload
- Resume Text Extraction
- Skill Extraction
- Bag of Words Similarity
- TF-IDF Similarity
- Sentence-BERT Semantic Similarity
- Combined Resume Matching Score
- Skill Gap Analysis
- Resume Improvement Suggestions
- Dataset Analysis and Visualization
- Downloadable Analysis Report

4. TECHNOLOGIES USED

Programming Language: Python

Frontend: Streamlit

NLP: Scikit-learn

Semantic Similarity: Sentence-BERT

PDF Processing: PyMuPDF

Data Analysis: Pandas

Visualization: Streamlit Charts

5. PROJECT FOLDER STRUCTURE

AI_Resume_Job_Recommender/
|
|-- app.py
|
|-- requirements.txt
|
|-- README_SETUP.txt
|
|-- data/
|   |-- resume-score-details/
|
|-- modules/
    |-- __init__.py
    |-- job_matcher.py
    |-- skill_extractor.py
    |-- model_evaluation.py

6. INSTALLATION STEPS

Step 1: Open the project folder in VS Code.

Step 2: Create and activate a virtual environment.

Windows PowerShell:

python -m venv venv

.\venv\Scripts\Activate.ps1

Step 3: Install the required libraries.

python -m pip install -r requirements.txt

7. RUN THE APPLICATION

Execute the following command:

python -m streamlit run app.py

The application will open in the browser.

8. WORKING METHODOLOGY

Step 1: User uploads a resume in PDF format.

Step 2: The system extracts text from the PDF.

Step 3: Skills are identified from the extracted text.

Step 4: User enters a job description.

Step 5: The system compares the resume and job description
using Bag of Words, TF-IDF and Sentence-BERT.

Step 6: A combined similarity score is calculated.

Step 7: Matched skills and missing skills are displayed.

Step 8: Resume improvement suggestions are generated.

Step 9: User can download the analysis report.

9. DATASET

The project uses a JSON-based resume profile dataset
containing information such as skills, education,
projects, certifications, achievements and experience.

The dataset analysis module provides descriptive
statistics and visualizations.

10. IMPORTANT NOTE

The similarity score indicates textual similarity
between a resume and a job description. It does not
represent the probability of selection or guarantee
employment.

====================================================
                  END OF README
====================================================
