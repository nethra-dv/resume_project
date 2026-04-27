from django.urls import path
from . import views

app_name = "analytics"

urlpatterns = [
    # Pages
    path("",              views.dashboard,   name="dashboard"),
    path("data/",         views.data_table,  name="data_table"),

    # JSON API
    path("api/all/",                    views.api_all_charts,               name="api_all"),
    path("api/salary-by-category/",    views.api_salary_by_category,       name="api_salary_cat"),
    path("api/education/",             views.api_education_distribution,    name="api_education"),
    path("api/experience-salary/",     views.api_experience_vs_salary,      name="api_exp_salary"),
    path("api/category-count/",        views.api_category_count,            name="api_cat_count"),
    path("api/gender/",                views.api_gender_distribution,       name="api_gender"),
    path("api/employment-type/",       views.api_employment_type,           name="api_employment"),
    path("api/age/",                   views.api_age_distribution,          name="api_age"),
    path("api/salary-trend-education/",views.api_salary_trend_by_education, name="api_sal_trend"),
    path("api/top-skills/",            views.api_top_skills,                name="api_skills"),
    path("api/company-size-salary/",   views.api_company_size_salary,       name="api_company"),
]
