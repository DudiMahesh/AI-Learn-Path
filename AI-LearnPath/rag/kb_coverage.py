"""
Knowledge Base Coverage Checker.
Identifies skills, topics, and careers that have no indexed documents in the sample KB / vector store.
"""
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def compute_kb_coverage(skills: list[str] = None, topics: list[str] = None, careers: list[str] = None) -> dict:
    kb_dir = os.path.join(ROOT_DIR, 'rag', 'knowledge_base', 'sample_documents')
    corpus_texts = []
    indexed_files = []
    if os.path.isdir(kb_dir):
        for fname in sorted(os.listdir(kb_dir)):
            fpath = os.path.join(kb_dir, fname)
            if os.path.isfile(fpath):
                indexed_files.append(fname)
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                        corpus_texts.append(f.read().lower())
                except Exception:
                    pass

    full_corpus = "\n".join(corpus_texts)

    def _missing(items):
        missing = []
        covered = []
        for item in (items or []):
            term = str(item).strip()
            if not term:
                continue
            if term.lower() in full_corpus:
                covered.append(term)
            else:
                missing.append(term)
        return covered, missing

    skills = skills or ["Physics", "Chemistry", "Biology", "Botany", "Zoology", "Python", "SQL", "Statistics", "Machine Learning"]
    topics = topics or ["Kinematics", "Thermodynamics", "Organic Chemistry", "Cell Biology", "Genetics", "SQL Joins", "Regression"]
    careers = careers or ["NEET (UG) 2026 Aspirant", "Data Scientist", "Full Stack Developer"]

    cov_skills, miss_skills = _missing(skills)
    cov_topics, miss_topics = _missing(topics)
    cov_careers, miss_careers = _missing(careers)

    return {
        "indexed_files": indexed_files,
        "total_files": len(indexed_files),
        "skills": {"covered": cov_skills, "missing": miss_skills},
        "topics": {"covered": cov_topics, "missing": miss_topics},
        "careers": {"covered": cov_careers, "missing": miss_careers},
    }


if __name__ == "__main__":
    import json
    print(json.dumps(compute_kb_coverage(), indent=2))
