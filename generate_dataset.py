"""
Generate a realistic resume dataset with 1200+ rows and 10+ columns.
Run this script once to create resume_data.csv
"""
import numpy as np
import pandas as pd
import random

np.random.seed(42)
random.seed(42)

N = 1250  # number of records

# ── Lookup tables ────────────────────────────────────────────────────────────
JOB_CATEGORIES = [
    "Data Science", "Web Development", "DevOps", "Machine Learning",
    "Cybersecurity", "Mobile Development", "Database Administration",
    "Cloud Computing", "UI/UX Design", "Business Analysis",
    "Network Engineering", "Software Testing", "Product Management",
    "Artificial Intelligence", "Blockchain Development",
]

EDUCATION_LEVELS = ["High School", "Associate", "Bachelor's", "Master's", "PhD"]
EDU_WEIGHTS      = [0.05, 0.10, 0.45, 0.30, 0.10]

GENDERS = ["Male", "Female", "Non-binary"]
GEN_WEIGHTS = [0.50, 0.45, 0.05]

LOCATIONS = [
    "New York", "San Francisco", "Austin", "Seattle", "Chicago",
    "Boston", "Los Angeles", "Denver", "Atlanta", "Miami",
    "London", "Toronto", "Bangalore", "Singapore", "Berlin",
]

EMPLOYMENT_TYPES = ["Full-time", "Part-time", "Contract", "Freelance", "Remote"]
COMPANY_SIZES    = ["Startup (1-50)", "Small (51-200)", "Medium (201-1000)", "Large (1000+)"]

SKILLS_MAP = {
    "Data Science":            ["Python", "R", "SQL", "Tableau", "Power BI", "Statistics", "Excel"],
    "Web Development":         ["JavaScript", "React", "HTML/CSS", "Node.js", "Django", "Vue.js", "TypeScript"],
    "DevOps":                  ["Docker", "Kubernetes", "CI/CD", "Terraform", "Ansible", "Linux", "AWS"],
    "Machine Learning":        ["TensorFlow", "PyTorch", "Scikit-learn", "NLP", "Computer Vision", "Python", "Keras"],
    "Cybersecurity":           ["Penetration Testing", "SIEM", "Firewalls", "Python", "Cryptography", "SOC", "Nmap"],
    "Mobile Development":      ["Swift", "Kotlin", "Flutter", "React Native", "iOS", "Android", "Firebase"],
    "Database Administration": ["PostgreSQL", "MySQL", "Oracle", "MongoDB", "Redis", "SQL", "Database Design"],
    "Cloud Computing":         ["AWS", "Azure", "GCP", "Terraform", "Serverless", "Microservices", "Docker"],
    "UI/UX Design":            ["Figma", "Adobe XD", "Sketch", "User Research", "Prototyping", "CSS", "Accessibility"],
    "Business Analysis":       ["JIRA", "Agile", "SQL", "Excel", "Stakeholder Management", "Tableau", "Documentation"],
    "Network Engineering":     ["Cisco", "Routing", "Switching", "BGP", "OSPF", "Network Security", "Linux"],
    "Software Testing":        ["Selenium", "JUnit", "Pytest", "Postman", "Test Planning", "Automation", "JIRA"],
    "Product Management":      ["Roadmapping", "Agile", "JIRA", "Data Analysis", "Stakeholder Mgmt", "A/B Testing", "Excel"],
    "Artificial Intelligence": ["Deep Learning", "NLP", "Python", "TensorFlow", "Reinforcement Learning", "MLOps", "OpenAI"],
    "Blockchain Development":  ["Solidity", "Ethereum", "Web3.js", "Smart Contracts", "Rust", "Python", "Cryptography"],
}

# Salary ranges per education level & category (USD / year)
SALARY_RANGES = {
    "Data Science":            (55_000, 160_000),
    "Machine Learning":        (70_000, 180_000),
    "Artificial Intelligence": (80_000, 200_000),
    "Web Development":         (50_000, 140_000),
    "Mobile Development":      (55_000, 150_000),
    "DevOps":                  (65_000, 160_000),
    "Cloud Computing":         (70_000, 170_000),
    "Cybersecurity":           (65_000, 165_000),
    "Database Administration": (50_000, 130_000),
    "Network Engineering":     (45_000, 120_000),
    "Software Testing":        (40_000, 110_000),
    "Business Analysis":       (50_000, 125_000),
    "Product Management":      (70_000, 175_000),
    "UI/UX Design":            (45_000, 120_000),
    "Blockchain Development":  (75_000, 190_000),
}

CERT_MAP = {
    "Data Science":            ["AWS Certified ML", "Google Data Analytics", "IBM Data Science"],
    "Web Development":         ["AWS Developer", "Meta Front-End", "Google UX Design"],
    "DevOps":                  ["CKA", "AWS DevOps", "HashiCorp Terraform"],
    "Machine Learning":        ["TensorFlow Developer", "AWS ML Specialty", "Google ML Engineer"],
    "Cybersecurity":           ["CISSP", "CEH", "CompTIA Security+"],
    "Mobile Development":      ["Google Android", "Apple Developer", "Flutter Certified"],
    "Database Administration": ["OCA", "MySQL Associate", "MongoDB Associate"],
    "Cloud Computing":         ["AWS Solutions Architect", "Azure Administrator", "GCP Associate"],
    "UI/UX Design":            ["Google UX Design", "Adobe Certified", "Nielsen Norman UX"],
    "Business Analysis":       ["CBAP", "PMI-PBA", "IIBA-ECBA"],
    "Network Engineering":     ["CCNA", "CCNP", "CompTIA Network+"],
    "Software Testing":        ["ISTQB", "Selenium Certified", "CSTE"],
    "Product Management":      ["PMP", "Scrum Master", "AIPMM CPM"],
    "Artificial Intelligence": ["DeepLearning.AI", "AWS AI Practitioner", "NVIDIA Deep Learning"],
    "Blockchain Development":  ["Certified Blockchain Developer", "Ethereum Developer", "Hyperledger"],
}

# ── Generators ────────────────────────────────────────────────────────────────
def random_name():
    first_names = [
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael",
        "Linda", "William", "Barbara", "David", "Susan", "Richard", "Jessica",
        "Joseph", "Sarah", "Thomas", "Karen", "Charles", "Lisa", "Daniel",
        "Priya", "Aditya", "Rahul", "Sneha", "Arjun", "Divya", "Ravi",
        "Ananya", "Vikram", "Pooja", "Sanjay", "Nisha", "Rohit", "Meera",
        "Lucas", "Emma", "Oliver", "Sophia", "Ethan", "Isabella", "Noah",
        "Mia", "Liam", "Charlotte", "Ava", "Elijah", "Amelia",
    ]
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
        "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
        "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
        "Patel", "Sharma", "Singh", "Kumar", "Gupta", "Shah", "Mehta",
        "Chen", "Wang", "Lee", "Kim", "Tanaka", "Müller", "Schmidt",
    ]
    return f"{random.choice(first_names)} {random.choice(last_names)}"


def salary_for(category, edu, exp):
    lo, hi = SALARY_RANGES[category]
    edu_mult = {"High School": 0.75, "Associate": 0.85, "Bachelor's": 1.0,
                "Master's": 1.15, "PhD": 1.30}[edu]
    exp_mult = 1 + exp * 0.035
    base = np.random.uniform(lo, hi) * edu_mult * exp_mult
    return int(np.clip(base, lo * 0.70, hi * 1.25))


def pick_skills(category):
    pool = SKILLS_MAP[category]
    k = random.randint(3, min(6, len(pool)))
    return ", ".join(random.sample(pool, k))


def pick_certs(category, edu):
    pool = CERT_MAP[category]
    n = 0 if edu == "High School" else random.randint(0, 2)
    return ", ".join(random.sample(pool, n)) if n else "None"


# ── Build rows ────────────────────────────────────────────────────────────────
rows = []
for i in range(N):
    category  = random.choice(JOB_CATEGORIES)
    edu       = np.random.choice(EDUCATION_LEVELS, p=EDU_WEIGHTS)
    gender    = np.random.choice(GENDERS, p=GEN_WEIGHTS)
    location  = random.choice(LOCATIONS)
    emp_type  = random.choice(EMPLOYMENT_TYPES)
    comp_size = random.choice(COMPANY_SIZES)
    age       = random.randint(21, 58)
    exp       = max(0, min(age - 21, random.randint(0, 20)))
    salary    = salary_for(category, edu, exp)
    skills    = pick_skills(category)
    certs     = pick_certs(category, edu)
    rating    = round(np.random.uniform(2.5, 5.0), 1)

    rows.append({
        "ID":              i + 1,
        "Name":            random_name(),
        "Age":             age,
        "Gender":          gender,
        "Category":        category,
        "Education_Level": edu,
        "Experience_Years": exp,
        "Skills":          skills,
        "Location":        location,
        "Employment_Type": emp_type,
        "Company_Size":    comp_size,
        "Annual_Salary":   salary,
        "Certifications":  certs,
        "Profile_Rating":  rating,
    })

df = pd.DataFrame(rows)
output_path = "resume_data.csv"
df.to_csv(output_path, index=False)

print(f"[OK] Dataset created: {output_path}")
print(f"     Rows: {len(df):,}  |  Columns: {len(df.columns)}")
print(f"\nColumn overview:\n{df.dtypes.to_string()}")
print(f"\nSample:\n{df.head(3).to_string()}")
