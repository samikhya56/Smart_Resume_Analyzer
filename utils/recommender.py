from utils.sql_nlp import sql_detect_domain, sql_recommend_jobs


def recommend_jobs(resume_text):
    domain_key, _, _ = sql_detect_domain(resume_text)
    return sql_recommend_jobs(resume_text, domain_key)
