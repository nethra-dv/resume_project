"""
analytics/views.py
──────────────────
All Django views. The main dashboard and JSON API endpoints
that feed the Chart.js charts via fetch().
"""
import json
from django.shortcuts import render
from django.http import JsonResponse

from .data_processor import (
    load_data,
    apply_filters,
    get_filter_options,
    get_kpis,
    chart_salary_by_category,
    chart_education_distribution,
    chart_experience_vs_salary,
    chart_category_count,
    chart_gender_distribution,
    chart_employment_type,
    chart_age_distribution,
    chart_salary_trend_by_education,
    chart_top_skills,
    chart_company_size_salary,
)


def _parse_filters(request) -> dict:
    """Extract filter params from GET or POST."""
    p = request.GET if request.method == "GET" else request.POST
    return {
        "category":   p.get("category", "All"),
        "education":  p.get("education", "All"),
        "location":   p.get("location", "All"),
        "gender":     p.get("gender", "All"),
        "employment": p.get("employment", "All"),
        "exp_min":    p.get("exp_min", ""),
        "exp_max":    p.get("exp_max", ""),
    }


# ── Main dashboard view ───────────────────────────────────────────────────────

def dashboard(request):
    df       = load_data()
    filters  = _parse_filters(request)
    filtered = apply_filters(df.copy(), filters)
    options  = get_filter_options(df)        # always full dataset for dropdowns

    context = {
        "filters":  filters,
        "options":  options,
        "kpis":     get_kpis(filtered),
        "total_raw": len(df),
    }
    return render(request, "analytics/dashboard.html", context)


# ── JSON API — each endpoint returns one chart's data ─────────────────────────

def _filtered_df(request):
    df      = load_data()
    filters = _parse_filters(request)
    return apply_filters(df.copy(), filters)


def api_salary_by_category(request):
    return JsonResponse(chart_salary_by_category(_filtered_df(request)))


def api_education_distribution(request):
    return JsonResponse(chart_education_distribution(_filtered_df(request)))


def api_experience_vs_salary(request):
    return JsonResponse(chart_experience_vs_salary(_filtered_df(request)))


def api_category_count(request):
    return JsonResponse(chart_category_count(_filtered_df(request)))


def api_gender_distribution(request):
    return JsonResponse(chart_gender_distribution(_filtered_df(request)))


def api_employment_type(request):
    return JsonResponse(chart_employment_type(_filtered_df(request)))


def api_age_distribution(request):
    return JsonResponse(chart_age_distribution(_filtered_df(request)))


def api_salary_trend_by_education(request):
    return JsonResponse(chart_salary_trend_by_education(_filtered_df(request)))


def api_top_skills(request):
    return JsonResponse(chart_top_skills(_filtered_df(request)))


def api_company_size_salary(request):
    return JsonResponse(chart_company_size_salary(_filtered_df(request)))


def api_all_charts(request):
    """Return ALL chart data in one request — used on initial page load."""
    df = _filtered_df(request)
    data = {
        "salary_by_category":       chart_salary_by_category(df),
        "education_distribution":   chart_education_distribution(df),
        "experience_vs_salary":     chart_experience_vs_salary(df),
        "category_count":           chart_category_count(df),
        "gender_distribution":      chart_gender_distribution(df),
        "employment_type":          chart_employment_type(df),
        "age_distribution":         chart_age_distribution(df),
        "salary_trend_by_education":chart_salary_trend_by_education(df),
        "top_skills":               chart_top_skills(df),
        "company_size_salary":      chart_company_size_salary(df),
        "kpis":                     get_kpis(df),
    }
    return JsonResponse(data)


# ── Data table view ───────────────────────────────────────────────────────────

def data_table(request):
    df      = load_data()
    filters = _parse_filters(request)
    filtered = apply_filters(df.copy(), filters)
    options  = get_filter_options(df)

    # Send first 200 rows to template
    records = filtered.head(200).to_dict(orient="records")
    context = {
        "filters":  filters,
        "options":  options,
        "records":  records,
        "columns":  list(filtered.columns),
        "total":    len(filtered),
        "kpis":     get_kpis(filtered),
    }
    return render(request, "analytics/data_table.html", context)
