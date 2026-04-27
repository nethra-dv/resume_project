"""
data_processor.py
─────────────────
Loads the resume CSV once, caches it in memory, and exposes
helper functions used by the Django views.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from django.conf import settings


# ── Load & cache the dataset ──────────────────────────────────────────────────

@lru_cache(maxsize=1)
def load_data() -> pd.DataFrame:
    path = Path(settings.RESUME_DATASET_PATH)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. "
            "Please run `python generate_dataset.py` first."
        )
    df = pd.read_csv(path)
    # Normalise column names
    df.columns = [c.strip() for c in df.columns]
    return df


# ── Filter helpers ────────────────────────────────────────────────────────────

def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Apply user-selected filters to the dataframe."""
    if filters.get("category") and filters["category"] != "All":
        df = df[df["Category"] == filters["category"]]
    if filters.get("education") and filters["education"] != "All":
        df = df[df["Education_Level"] == filters["education"]]
    if filters.get("location") and filters["location"] != "All":
        df = df[df["Location"] == filters["location"]]
    if filters.get("gender") and filters["gender"] != "All":
        df = df[df["Gender"] == filters["gender"]]
    if filters.get("employment") and filters["employment"] != "All":
        df = df[df["Employment_Type"] == filters["employment"]]
    exp_min = filters.get("exp_min")
    exp_max = filters.get("exp_max")
    if exp_min not in (None, ""):
        df = df[df["Experience_Years"] >= int(exp_min)]
    if exp_max not in (None, ""):
        df = df[df["Experience_Years"] <= int(exp_max)]
    return df


# ── Chart data builders ───────────────────────────────────────────────────────

def get_filter_options(df: pd.DataFrame) -> dict:
    """Return sorted unique values for every filter dropdown."""
    return {
        "categories":   sorted(df["Category"].dropna().unique().tolist()),
        "educations":   sorted(df["Education_Level"].dropna().unique().tolist()),
        "locations":    sorted(df["Location"].dropna().unique().tolist()),
        "genders":      sorted(df["Gender"].dropna().unique().tolist()),
        "employments":  sorted(df["Employment_Type"].dropna().unique().tolist()),
    }


def chart_salary_by_category(df: pd.DataFrame) -> dict:
    """Average salary per job category — Bar chart."""
    grp = (
        df.groupby("Category")["Annual_Salary"]
        .mean()
        .round(0)
        .sort_values(ascending=False)
    )
    return {
        "labels": grp.index.tolist(),
        "values": grp.values.tolist(),
        "title": "Average Annual Salary by Job Category",
        "type":  "bar",
        "color": "salary",
    }


def chart_education_distribution(df: pd.DataFrame) -> dict:
    """Education level distribution — Pie chart."""
    grp = df["Education_Level"].value_counts()
    return {
        "labels": grp.index.tolist(),
        "values": grp.values.tolist(),
        "title": "Education Level Distribution",
        "type":  "pie",
    }


def chart_experience_vs_salary(df: pd.DataFrame) -> dict:
    """Mean salary per year-of-experience bucket — Line chart."""
    grp = (
        df.groupby("Experience_Years")["Annual_Salary"]
        .mean()
        .round(0)
        .reset_index()
        .sort_values("Experience_Years")
    )
    return {
        "labels": grp["Experience_Years"].tolist(),
        "values": grp["Annual_Salary"].tolist(),
        "title": "Experience vs Average Salary (Line)",
        "type":  "line",
        "color": "experience",
    }


def chart_category_count(df: pd.DataFrame) -> dict:
    """Number of resumes per job category — Bar chart."""
    grp = df["Category"].value_counts().sort_values(ascending=False)
    return {
        "labels": grp.index.tolist(),
        "values": grp.values.tolist(),
        "title": "Resume Count by Job Category",
        "type":  "bar",
        "color": "count",
    }


def chart_gender_distribution(df: pd.DataFrame) -> dict:
    """Gender distribution — Doughnut / Pie chart."""
    grp = df["Gender"].value_counts()
    return {
        "labels": grp.index.tolist(),
        "values": grp.values.tolist(),
        "title": "Gender Distribution",
        "type":  "doughnut",
    }


def chart_employment_type(df: pd.DataFrame) -> dict:
    """Employment type breakdown — Polar area / Pie chart."""
    grp = df["Employment_Type"].value_counts()
    return {
        "labels": grp.index.tolist(),
        "values": grp.values.tolist(),
        "title": "Employment Type Breakdown",
        "type":  "polarArea",
    }


def chart_age_distribution(df: pd.DataFrame) -> dict:
    """Age frequency histogram — Bar chart."""
    bins  = list(range(20, 62, 4))
    labels = [f"{b}-{b+3}" for b in bins[:-1]]
    counts, _ = np.histogram(df["Age"].dropna().values, bins=bins)
    return {
        "labels": labels,
        "values": counts.tolist(),
        "title": "Age Distribution",
        "type":  "bar",
        "color": "age",
    }


def chart_salary_trend_by_education(df: pd.DataFrame) -> dict:
    """
    Multi-line chart: for each education level, average salary across
    experience years (0-20).
    """
    edu_order = ["High School", "Associate", "Bachelor's", "Master's", "PhD"]
    exp_range = list(range(0, 21))
    datasets  = []
    for edu in edu_order:
        sub = df[df["Education_Level"] == edu]
        if sub.empty:
            continue
        grp = (
            sub.groupby("Experience_Years")["Annual_Salary"]
            .mean()
            .round(0)
            .reindex(exp_range)
        )
        datasets.append({
            "label":  edu,
            "values": [int(v) if not np.isnan(v) else None for v in grp.values],
        })
    return {
        "labels":   exp_range,
        "datasets": datasets,
        "title":    "Salary Trend by Education Level",
        "type":     "multiline",
    }


def chart_top_skills(df: pd.DataFrame) -> dict:
    """Top 15 most-mentioned skills across all resumes — Horizontal bar."""
    all_skills = []
    for cell in df["Skills"].dropna():
        all_skills.extend([s.strip() for s in str(cell).split(",")])
    series = pd.Series(all_skills).value_counts().head(15)
    return {
        "labels": series.index.tolist(),
        "values": series.values.tolist(),
        "title": "Top 15 Most Common Skills",
        "type":  "horizontalBar",
        "color": "skills",
    }


def chart_company_size_salary(df: pd.DataFrame) -> dict:
    """Average salary by company size — Bar chart."""
    order = ["Startup (1-50)", "Small (51-200)", "Medium (201-1000)", "Large (1000+)"]
    grp = (
        df.groupby("Company_Size")["Annual_Salary"]
        .mean()
        .round(0)
        .reindex(order)
        .dropna()
    )
    return {
        "labels": grp.index.tolist(),
        "values": grp.values.tolist(),
        "title": "Average Salary by Company Size",
        "type":  "bar",
        "color": "company",
    }


# ── Summary KPIs ──────────────────────────────────────────────────────────────

def get_kpis(df: pd.DataFrame) -> dict:
    """Return key performance indicator numbers shown on the dashboard cards."""
    return {
        "total_resumes":   int(len(df)),
        "avg_salary":      int(df["Annual_Salary"].mean()) if not df.empty else 0,
        "avg_experience":  round(float(df["Experience_Years"].mean()), 1) if not df.empty else 0,
        "avg_rating":      round(float(df["Profile_Rating"].mean()), 2) if not df.empty else 0,
        "top_category":    df["Category"].mode()[0] if not df.empty else "N/A",
        "top_location":    df["Location"].mode()[0] if not df.empty else "N/A",
        "unique_skills":   int(
            pd.Series([
                s.strip()
                for cell in df["Skills"].dropna()
                for s in str(cell).split(",")
            ]).nunique()
        ),
    }
