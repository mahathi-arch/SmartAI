import spacy
import pypdf
import os
from .gemini_client import call_gemini

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

def parse_resume(file_path: str) -> dict:
    text = ""
    try:
        if file_path.endswith(".pdf"):
            reader = pypdf.PdfReader(file_path)
            text = " ".join([page.extract_text() for page in reader.pages if page.extract_text()])
        elif file_path.endswith(".docx"):
            from docx import Document
            doc = Document(file_path)
            text = "\n".join([p.text for p in doc.paragraphs])
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return {"error": str(e)}

    # Basic spaCy processing (optional, could be used for local NER if needed)
    # doc_nlp = nlp(text)
    
    prompt = f"""
Extract all technical skills, tools, programming languages, frameworks,
certifications, and soft skills from this resume text.
Return ONLY a JSON object:
{{"skills": ["skill1", "skill2", ...], "education": ["..."], "experience": ["..."]}}

Resume text:
{text[:4000]}
"""
    result = call_gemini(prompt)
    if not result or "skills" not in result:
        # Fallback local scanning if Gemini API quota is hit
        print("Falling back to local keyword extraction...")
        import json
        fallback_skills = []
        try:
            kb_path = os.path.join(os.path.dirname(__file__), "../knowledge_base/job_skills.json")
            with open(kb_path, 'r') as f:
                kb = json.load(f)
                all_known_skills = set(skill.lower() for roles in kb.values() for skill in roles)
                text_lower = text.lower()
                for skill in all_known_skills:
                    if skill in text_lower or skill.replace(" ", "") in text_lower:
                        fallback_skills.append(skill.title())
        except Exception as fallback_err:
            print("Fallback failed:", fallback_err)
        
        result = {
            "skills": list(set(fallback_skills)),
            "education": ["Education details fallback captured by ATS"],
            "experience": ["Experience details fallback captured by ATS"]
        }
        
    return result
