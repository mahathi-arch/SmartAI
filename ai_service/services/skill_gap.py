import json, os

KB_PATH = os.path.join(os.path.dirname(__file__), "../knowledge_base/job_skills.json")

def analyze_skill_gap(extracted_skills: list, job_role: str) -> dict:
    if not os.path.exists(KB_PATH):
        return {"error": "Knowledge base not found"}
        
    with open(KB_PATH) as f:
        JOB_SKILLS_DB = json.load(f)

    required = JOB_SKILLS_DB.get(job_role.lower().replace(" ", "_"), [])
    if not required:
        # Fallback if exact match not found
        required = JOB_SKILLS_DB.get("software_engineer", [])

    extracted_lower = [s.lower() for s in extracted_skills]

    matched = [s for s in required if s.lower() in extracted_lower]
    missing = [s for s in required if s.lower() not in extracted_lower]

    gap_score = round(len(matched) / len(required) * 100, 1) if required else 0

    return {
        "job_role": job_role,
        "matched_skills": matched,
        "missing_skills": missing,
        "gap_score": gap_score,
        "readiness_level": "High" if gap_score >= 70 else "Medium" if gap_score >= 40 else "Low"
    }
