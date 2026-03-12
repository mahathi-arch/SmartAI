import google.generativeai as genai
import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

def _get_available_models():
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    try:
        models = [m.name.replace('models/', '') for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        # Prioritize flash models (2.5, 2.0, 1.5)
        models.sort(key=lambda x: ("1.5-flash" in x or "2.0-flash" in x or "2.5-flash" in x), reverse=True)
        return models if models else ["gemini-1.5-flash", "gemini-pro"]
    except Exception:
        return ["gemini-1.5-flash", "gemini-pro"]

def _execute_with_fallback(prompt: str, is_json: bool = False):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    models_to_try = _get_available_models()
    
    last_error = None
    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            if not response or not response.text:
                continue
            
            text = response.text.strip()
            if is_json:
                # Robust JSON extraction
                json_match = re.search(r'\[.*\]|\{.*\}', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                return json.loads(text)
            return text
        except Exception as e:
            last_error = e
            print(f"Model {model_name} failed: {e}")
            continue
            
    print(f"All Gemini models failed. Last error: {last_error}")
    return {} if is_json else ""

def call_gemini(prompt: str) -> dict:
    return _execute_with_fallback(prompt, is_json=True)

def call_gemini_text(prompt: str) -> str:
    return _execute_with_fallback(prompt, is_json=False)

def generate_roadmap(missing_skills: list, job_role: str) -> str:
    prompt = f"""
You are a professional career coach. A student is preparing for a {job_role} interview.
They are missing these high-priority skills: {', '.join(missing_skills)}

Generate a highly detailed, comprehensive 4-week personalized learning roadmap. 
For each week (Week 1 to Week 4), provide:
1. **Focus Area Title**: A clear heading for the week.
2. **Day-by-Day Schedule**: A specific breakdown of what to study from Day 1 to Day 7.
3. **Primary Concept Deep Dive**: Explain 'Why' these specific topics are critical for a {job_role}.
4. **Curated Resources**: List specific textbooks, documentation links, and specialized video courses (free/open-source).
5. **Practical Milestone**: A mini-project or specific coding exercise to complete by the end of the week.
6. **Self-Assessment Quiz Questions**: 3 questions the student should be able to answer after the week.

Format the output clearly using Markdown headers and bullet points. Make it actionable, technical, and extremely detailed to ensure the student is ready for a {job_role} interview.
"""
    res = call_gemini_text(prompt)
    if not res:
        # Emergency Role-Specific Fallback Content
        fallbacks = {
            "ml_engineer": f"""
## **4-Week Emergency ML Roadmap for {job_role}**
### **Week 1: Statistical Foundations & Feature Engineering**
* **Theory:** Probability distributions, hypothesis testing, and dimensionality reduction.
* **Practice:** Perform EDA and feature engineering on a raw 1M-row dataset.
### **Week 2: Supervised & Unsupervised Learning**
* **Theory:** Deep dive into SVMs, Random Forests, and Gradient Boosting Optimizations.
* **Practice:** Build a classification pipeline with hyperparameter tuning.
### **Week 3: Deep Learning & Neural Architectures**
* **Theory:** Backpropagation internals, CNNs, and RNN/Transformer basics.
* **Practice:** Implement a basic image classifier or NLP sentiment analyzer.
### **Week 4: MLOps & Model Deployment**
* **Practice:** Containerize a model and deploy as a REST API with monitoring.
""",
            "data_analyst": f"""
## **4-Week Emergency Data Roadmap for {job_role}**
### **Week 1: SQL Mastery & Advanced Joins**
* **Theory:** CTEs, Window Functions, and Query Optimization.
* **Practice:** Solve 20 complex SQL reporting challenges.
### **Week 2: Python for Data Analysis**
* **Theory:** Pandas vectorized operations and NumPy performance.
* **Practice:** Automate a spreadsheet cleaning workflow entirely in Python.
### **Week 3: Statistical Visualization & BI Tools**
* **Theory:** Narrative storytelling and dashboard design principles.
* **Practice:** Build a Tableau or PowerBI dashboard from a messy dataset.
### **Week 4: Business Case Studies & Communication**
* **Practice:** Perform a full end-to-end analysis on a retail dataset.
""",
            "frontend_developer": f"""
## **4-Week Emergency Frontend Roadmap for {job_role}**
### **Week 1: Deep JS & React Internals**
* **Theory:** The Virtual DOM, reconciliation, and advanced hook behaviors.
* **Practice:** Build a custom state management hook from scratch.
### **Week 2: Advanced CSS & Performance UI**
* **Theory:** CSS-in-JS vs Modules, Web Vitals, and Lighthouse scores.
* **Practice:** Refactor a slow page to achieve a 95+ performance score.
### **Week 3: State Management & Testing**
* **Theory:** Redux Toolkit vs Zustand, and Unit/E2E testing principles.
* **Practice:** Implement full test coverage for a complex interactive form.
### **Week 4: Build Tools & Deployment**
* **Practice:** Optimize a Vite/Webpack build for production use.
"""
        }
        
        # Generic Default for others (Software Engineer / Backend)
        res = fallbacks.get(job_role.lower(), f"""
## **4-Week Emergency Roadmap Pipeline for {job_role}**
### **Week 1: Core Fundamentals & Refactoring**
* **Theory:** Deep dive into foundational design patterns and standard library operations.
* **Practice:** Reverse engineer 2 mid-sized repositories related to your {job_role} field.
### **Week 2: Systems Architecture & Scaling**
* **Theory:** Understand load balancers, caching methodologies, and async models.
* **Practice:** Construct a resilient messaging queue or load balancer sandbox.
### **Week 3: Cloud Engineering & Orchestration**
* **Theory:** Master multi-stage Docker builds and Kubernetes Pod lifetimes.
* **Practice:** Migrate a monolith micro-service cluster to a containerized platform.
### **Week 4: Final Integration & Interview Polish**
* **Theory:** Advanced system telemetry and mock interview simulation.
* **Practice:** Execute a final end-to-end audit of your projects.
""")
    return res

def generate_questions(job_role: str, skills: list, count: int = 10) -> list:
    # Force count to 10 as per user requirement
    count = 10
    prompt = f"""
You are an expert technical interviewer for a {job_role} position. 
The candidate has the following skills: {', '.join(skills[:8])}.

Generate exactly {count} professional interview questions.

MANDATORY STRUCTURE:
1. Question 1 MUST be: "Welcome! To start off, could you please introduce yourself and walk me through your journey toward becoming a {job_role}?"
2. Questions 2-10 MUST be a mix of:
   - Technical deep dives into the skills listed above (4 questions)
   - Real-world architecture/problem-solving scenarios for a {job_role} (3 questions)
   - Behavioral questions using the STAR method (2 questions)

TECHNICAL DEPTH REQUIREMENT:
The questions should be challenging and specific to the {job_role} role. Avoid generic questions.

Return ONLY a valid JSON array of objects. Each object MUST have:
[
  {{
    "QuestionID": "unique_id",
    "Text": "The full text of the question",
    "Difficulty": "hard/medium/easy",
    "Type": "technical/behavioral/intro",
    "SkillsTested": ["List exactly 1 or 2 skills from the provided list that this question primarily tests"],
    "ExpectedKeywords": ["at least 3 specific technical keywords or concepts expected in the answer"]
  }}
]
"""
    result = call_gemini(prompt)
    processed_res = result if isinstance(result, list) else result.get("questions", []) if isinstance(result, dict) else []
    
    if not processed_res or len(processed_res) < 10:
        # High-quality 10-question fallback with explicit skill tagging
        s1 = skills[0] if len(skills) > 0 else "General"
        s2 = skills[1] if len(skills) > 1 else "Engineering"
        s3 = skills[2] if len(skills) > 2 else "Development"
        
        processed_res = [
            {"QuestionID": "f1", "Text": f"Welcome! To start off, could you please introduce yourself and walk me through your journey toward becoming a {job_role}?", "Difficulty": "easy", "Type": "intro", "SkillsTested": ["Human Resource"], "ExpectedKeywords": ["experience", "projects", "background"]},
            {"QuestionID": "f2", "Text": f"In a high-scale {s1} environment, how do you manage state and consistency?", "Difficulty": "hard", "Type": "technical", "SkillsTested": [s1], "ExpectedKeywords": ["ACID", "CAP theorem", "distributed systems"]},
            {"QuestionID": "f3", "Text": "How do you ensure code quality and maintainability in a high-pressure production environment?", "Difficulty": "medium", "Type": "technical", "SkillsTested": ["Management"], "ExpectedKeywords": ["testing", "CI/CD", "code review"]},
            {"QuestionID": "f4", "Text": f"What are the most common performance bottlenecks you encounter when working with {s2}?", "Difficulty": "hard", "Type": "technical", "SkillsTested": [s2], "ExpectedKeywords": ["profiling", "caching", "optimization"]},
            {"QuestionID": "f5", "Text": "Describe a time you had a technical disagreement with a teammate. How was it resolved?", "Difficulty": "medium", "Type": "behavioral", "SkillsTested": ["Soft Skills"], "ExpectedKeywords": ["collaboration", "conflict resolution", "compromise"]},
            {"QuestionID": "f6", "Text": f"How would you optimize a data-heavy application using {s3}?", "Difficulty": "hard", "Type": "technical", "SkillsTested": [s3], "ExpectedKeywords": ["asynchronous", "lazy loading", "virtualization"]},
            {"QuestionID": "f7", "Text": "How do you stay updated with the rapidly changing landscape of tools and frameworks?", "Difficulty": "easy", "Type": "behavioral", "SkillsTested": ["Soft Skills"], "ExpectedKeywords": ["learning", "community", "professional growth"]},
            {"QuestionID": "f8", "Text": "What are your strategies for debugging unpredictable race conditions in a distributed system?", "Difficulty": "hard", "Type": "technical", "SkillsTested": [s1, s2], "ExpectedKeywords": ["concurrency", "distributed logs", "idempotency"]},
            {"QuestionID": "f9", "Text": "Tell me about a time you had to learn a completely new technology on the fly for a critical deadline.", "Difficulty": "medium", "Type": "behavioral", "SkillsTested": ["Soft Skills"], "ExpectedKeywords": ["adaptability", "efficiency", "fast learning"]},
            {"QuestionID": "f10", "Text": f"Why is a {job_role} role at this specific stage of your career the right move for you?", "Difficulty": "medium", "Type": "role-fit", "SkillsTested": ["Human Resource"], "ExpectedKeywords": ["motivation", "career goal", "alignment"]}
        ]
        
    return processed_res[:10]

def evaluate_with_gemini(question: str, answer: str, expected_keywords: list) -> dict:
    prompt = f"""
You are an expert technical interviewer for a modern tech company. Evaluate the candidate's answer based on the Master Build Prompt criteria.

Evaluation Criteria:
1. **Consistency**: Does the answer hold together logically?
2. **Technical Depth**: Does it delve into implementations, metrics, or architecture?
3. **Industry Terminology**: Does the candidate use standard tech jargon (e.g., 'idempotency', 'race condition', 'latency') correctly?

Question: {question}
Expected Keywords: {', '.join(expected_keywords)}
Candidate Answer: {answer}

Return ONLY a valid JSON object:
{{
  "Score": (integer 0-100),
  "Comments": "A detailed technical critique (consistent, correct, specific metrics)", 
  "Breakdown": {{
    "Consistency": (0-100),
    "TechnicalDepth": (0-100),
    "Terminology": (0-100)
  }},
  "MatchedKeywords": ["which terms was used?"]
}}
"""
    result = call_gemini(prompt)
    if not result:
        return {
            "Score": 50,
            "Comments": "AI Engine timeout. Please check your internet connection.",
            "Breakdown": {"Consistency": 50, "TechnicalDepth": 50, "Terminology": 50},
            "MatchedKeywords": []
        }
    return result
