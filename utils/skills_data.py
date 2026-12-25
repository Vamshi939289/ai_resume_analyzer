TECH_SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "php", "ruby", "go", "kotlin", "swift", "sql",
    "mysql", "postgresql", "mongodb", "sqlite", "redis", "html", "css", "bootstrap", "react", "angular", "vue",
    "node.js", "express", "django", "flask", "fastapi", "spring boot", "rest api", "graphql", "git", "github",
    "docker", "kubernetes", "aws", "azure", "gcp", "linux", "jenkins", "ci/cd", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "keras", "machine learning", "deep learning", "nlp", "spacy",
    "nltk", "opencv", "data analysis", "data visualization", "power bi", "tableau", "excel", "matplotlib",
    "statistics", "etl", "hadoop", "spark", "selenium", "junit", "pytest", "jira", "figma", "agile", "scrum",
    "microservices", "android", "flutter", "react native", "tailwind", "jquery", "oop", "data structures",
]
SOFT_SKILLS = [
    "communication", "teamwork", "leadership", "problem solving", "critical thinking", "time management",
    "adaptability", "creativity", "collaboration", "analytical", "decision making", "presentation",
    "negotiation", "mentoring", "attention to detail", "project management",
]
ROLE_SKILLS = {
    "Python Developer": ["python", "django", "flask", "sql", "git", "rest api", "pytest"],
    "Full Stack Developer": ["html", "css", "javascript", "react", "node.js", "sql", "git", "rest api"],
    "Frontend Developer": ["html", "css", "javascript", "react", "typescript", "bootstrap", "git", "figma"],
    "Backend Developer": ["python", "java", "sql", "rest api", "docker", "git", "postgresql", "redis"],
    "Data Analyst": ["python", "sql", "excel", "pandas", "power bi", "tableau", "statistics", "data visualization"],
    "Machine Learning Engineer": ["python", "machine learning", "scikit-learn", "tensorflow", "pandas", "numpy", "deep learning", "pytorch"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "linux", "jenkins", "ci/cd", "git", "azure"],
    "Android Developer": ["java", "kotlin", "android", "flutter", "git", "rest api"],
    "QA / Test Engineer": ["selenium", "pytest", "junit", "jira", "sql", "agile"],
}
DOMAIN_SKILLS = {
    "Web Development": ["html", "css", "javascript", "typescript", "react", "angular", "vue", "node.js",
                        "express", "django", "flask", "fastapi", "spring boot", "rest api", "graphql"],
    "Backend Engineering": ["python", "java", "go", "php", "ruby", "django", "flask", "fastapi", "spring boot",
                            "sql", "mysql", "postgresql", "mongodb", "redis", "rest api", "microservices"],
    "Frontend Engineering": ["html", "css", "javascript", "typescript", "react", "angular", "vue", "bootstrap",
                             "tailwind", "jquery", "figma"],
    "Data Analytics": ["python", "sql", "mysql", "postgresql", "pandas", "numpy", "data analysis",
                       "data visualization", "power bi", "tableau", "excel", "statistics", "etl"],
    "AI & Machine Learning": ["python", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
                              "machine learning", "deep learning", "nlp", "spacy", "nltk", "opencv"],
    "DevOps & Cloud": ["docker", "kubernetes", "aws", "azure", "gcp", "linux", "jenkins", "ci/cd",
                       "microservices"],
    "Mobile App Development": ["java", "kotlin", "swift", "android", "flutter", "react native", "rest api"],
    "Quality Assurance": ["selenium", "pytest", "junit", "jira", "sql", "agile", "scrum"],
}
STOPWORDS = set("""a an the and or of to in for on with at by from as is are was were be been this that these those it its
i my me we our you your he she they them their will can may have has had do does did not no yes using used use work
worked working experience year years project projects team company role responsibilities also etc more such than then
which who whom into over under about after before between during within across per via new""".split())
