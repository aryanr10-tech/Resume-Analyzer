
import json
from pathlib import Path
from collections import Counter

import pandas as pd


# DATASET PATH

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_ROOT / "data" / "resume-score-details"


# HELPER FUNCTIONS

def load_resume_records(dataset_path=DATASET_DIR):
    """Load all JSON resume records from the dataset folder."""

    records = []

    dataset_path = Path(dataset_path)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset folder not found: {dataset_path}"
        )

    json_files = list(dataset_path.rglob("*.json"))

    for file_path in json_files:

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                data["_source_file"] = file_path.name
                records.append(data)

            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        item["_source_file"] = file_path.name
                        records.append(item)

        except (json.JSONDecodeError, OSError) as error:
            print(f"Could not read {file_path.name}: {error}")

    return records


def to_list(value):
    """Convert different field formats into a list."""

    if value is None:
        return []

    if isinstance(value, list):
        return value

    if isinstance(value, dict):
        return list(value.values())

    if isinstance(value, str):
        return [value] if value.strip() else []

    return []


def extract_record_skills(record):
    """Extract skills from one resume record."""

    skills = record.get("skills", [])

    extracted = []

    if isinstance(skills, dict):

        for value in skills.values():
            extracted.extend(to_list(value))

    else:
        extracted.extend(to_list(skills))

    cleaned = []

    for skill in extracted:

        if isinstance(skill, str) and skill.strip():
            cleaned.append(skill.strip())

        elif isinstance(skill, dict):
            name = (
                skill.get("name")
                or skill.get("skill")
                or skill.get("title")
            )

            if name:
                cleaned.append(str(name).strip())

    return sorted(set(cleaned))


def count_entries(value):
    """Count entries in list, dictionary or string fields."""

    if value is None:
        return 0

    if isinstance(value, (list, dict)):
        return len(value)

    if isinstance(value, str):
        return 1 if value.strip() else 0

    return 0


# MAIN DATASET ANALYSIS

def analyze_dataset(dataset_path=DATASET_DIR):
    """Perform descriptive analysis of the resume dataset."""

    records = load_resume_records(dataset_path)

    if not records:
        raise ValueError(
            "No valid resume records found in the dataset."
        )

    total_resumes = len(records)

    skill_counter = Counter()

    profile_rows = []
    education_rows = []

    complete_profiles = 0

    total_skills = 0
    total_projects = 0
    total_certifications = 0

    fields = [
        "name",
        "email_id",
        "number",
        "location",
        "skills",
        "projects",
        "education",
        "certifications",
        "executive_summary",
        "employment_history"
    ]

    missing_counter = {
        field: 0 for field in fields
    }

    for record in records:

        skills = extract_record_skills(record)

        projects = count_entries(record.get("projects"))
        certifications = count_entries(
            record.get("certifications")
        )

        total_skills += len(skills)
        total_projects += projects
        total_certifications += certifications

        skill_counter.update(skills)

        # Check profile completeness
        available_fields = 0

        for field in fields:

            value = record.get(field)

            if value is None or value == "" or value == [] or value == {}:
                missing_counter[field] += 1
            else:
                available_fields += 1

        if available_fields == len(fields):
            complete_profiles += 1

        profile_rows.append({
            "Name": record.get("name", "Not Available"),
            "Location": record.get("location", "Not Available"),
            "Number of Skills": len(skills),
            "Number of Projects": projects,
            "Number of Certifications": certifications
        })

        # Education information
        education = record.get("education")

        for item in to_list(education):

            if isinstance(item, dict):

                education_rows.append({
                    "Institution": item.get(
                        "institution",
                        item.get("college", "Not Available")
                    ),
                    "Degree": item.get(
                        "degree",
                        item.get("qualification", "Not Available")
                    ),
                    "Field": item.get(
                        "field",
                        item.get("major", "Not Available")
                    )
                })

            elif isinstance(item, str):

                education_rows.append({
                    "Institution": item,
                    "Degree": "Not Available",
                    "Field": "Not Available"
                })

    # Dataset summary
    summary = {
        "total_resumes": total_resumes,

        "unique_skills": len(skill_counter),

        "complete_profiles": complete_profiles,

        "average_skills": round(
            total_skills / total_resumes, 2
        ),

        "average_projects": round(
            total_projects / total_resumes, 2
        ),

        "average_certifications": round(
            total_certifications / total_resumes, 2
        )
    }

    # Top 15 skills
    top_skills = pd.DataFrame(
        skill_counter.most_common(15),
        columns=["Skill", "Count"]
    )

    # Missing data analysis
    missing_data = pd.DataFrame([
        {
            "Field": field.replace("_", " ").title(),
            "Missing Records": count,
            "Available Records": total_resumes - count
        }
        for field, count in missing_counter.items()
    ])

    # Profile information
    profiles = pd.DataFrame(profile_rows)

    # Education information
    education_data = pd.DataFrame(education_rows)

    return {
        "summary": summary,
        "profiles": profiles,
        "top_skills": top_skills,
        "missing_data": missing_data,
        "education_data": education_data
    }


# BACKWARD-COMPATIBLE FUNCTION

def evaluate_model(dataset_path=DATASET_DIR):
    """
    Compatibility function for older project code.
    Performs dataset analysis, not predictive model evaluation.
    """

    return analyze_dataset(dataset_path)
