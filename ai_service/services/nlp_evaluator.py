from sentence_transformers import SentenceTransformer, util
import language_tool_python

# Lazy loading models
sem_model = None
grammar_tool = None

def get_models():
    global sem_model, grammar_tool
    if sem_model is None:
        sem_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    if grammar_tool is None:
        grammar_tool = language_tool_python.LanguageTool("en-US")
    return sem_model, grammar_tool

def evaluate_answer(question: str, answer: str, expected_keywords: list) -> dict:
    model, tool = get_models()

    # 1. RELEVANCE — semantic similarity
    q_emb = model.encode(question, convert_to_tensor=True)
    a_emb = model.encode(answer, convert_to_tensor=True)
    cos_score = float(util.cos_sim(q_emb, a_emb))
    
    # Adjust relevance: if it's very short, penalize relevance even if keywords match
    word_count = len(answer.split())
    relevance = cos_score * 100
    if word_count < 15:
        relevance *= 0.8 # Penalty for extremely short answers
    
    # 2. COMPLETENESS — keyword coverage
    matched_kw = [kw for kw in expected_keywords if kw.lower() in answer.lower()]
    completeness = (len(matched_kw) / len(expected_keywords) * 100) if expected_keywords else 50.0

    # 3. GRAMMATICAL CORRECTNESS
    errors = tool.check(answer)
    grammar = max(0.0, 100.0 - len(errors) * 10)

    # 4. LOGICAL COHERENCE — structure + length
    coherence = min(100.0, (word_count / 80) * 100)

    total = (relevance * 0.35 + completeness * 0.25 + grammar * 0.20 + coherence * 0.20)

    strengths, improvements = [], []
    
    if cos_score > 0.85 and word_count < 20:
        improvements.append("Avoid repeating the question — provide more technical depth")
    
    if relevance >= 75: strengths.append("Answer is technically aligned with the question")
    elif relevance < 50: improvements.append("Focus on technical specifics and architecture patterns")
    
    if completeness >= 70: strengths.append("Strong coverage of domain-specific terminology")
    else:
        missing = [k for k in expected_keywords if k.lower() not in answer.lower()]
        if missing:
            improvements.append(f"Incorporate these concepts: {', '.join(missing[:3])}")
        
    if grammar >= 85: strengths.append("Professional and clear language")
    
    if word_count < 30:
        improvements.append("Elaborate further: aim for 3-5 sentences with technical details")

    return {
        "Score": round(total, 1),
        "Comments": "; ".join(improvements) if improvements else "Great answer!",
        "Breakdown": {
            "relevance": round(relevance, 1),
            "completeness": round(completeness, 1),
            "grammatical_correctness": round(grammar, 1),
            "logical_coherence": round(coherence, 1),
        },
        "matched_keywords": matched_kw,
        "strengths": strengths,
        "areas_of_improvement": improvements,
    }
