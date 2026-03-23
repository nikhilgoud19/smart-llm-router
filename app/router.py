from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re

from data.query_examples import simple_queries, complex_queries, complexity_keywords

model = SentenceTransformer("all-MiniLM-L6-v2")

simple_emb = model.encode(simple_queries)
complex_emb = model.encode(complex_queries)


def keyword_complexity_score(query, keywords):
    query_lower = query.lower()
    hits = []

    for kw in keywords:
        if kw in query_lower:
            hits.append(kw)

    score = len(hits) / max(len(keywords), 1)
    return score, hits


def is_definition_style_query(query):
    q = query.lower().strip()

    patterns = [
        r"^what is\b",
        r"^define\b",
        r"^explain .* in simple terms\b",
        r"^what does .* mean\b"
    ]

    return any(re.search(pattern, q) for pattern in patterns)

def has_comparison_intent(query):
    q = query.lower().strip()

    comparison_patterns = [
        r"\bdifference between\b",
        r"\bcompare\b",
        r"\btradeoff\b",
        r"\btradeoffs\b",
        r"\bpros and cons\b"
    ]

    return any(re.search(pattern, q) for pattern in comparison_patterns)

def confidence_label(conf):
    if conf >= 0.20:
        return "high"
    elif conf >= 0.08:
        return "medium"
    else:
        return "low"


def route_query(query):
    query_emb = model.encode([query])

    simple_score = cosine_similarity(query_emb, simple_emb).mean()
    complex_score = cosine_similarity(query_emb, complex_emb).mean()

    keyword_score, hits = keyword_complexity_score(query, complexity_keywords)

    definition_style = is_definition_style_query(query)
    comparison_intent = has_comparison_intent(query)
    
    adjusted_keyword_score = keyword_score
    
    # If it's a definition-style query, reduce keyword impact strongly
    if definition_style:
        adjusted_keyword_score *= 0.3
    
    final_complex_score = (0.65 * complex_score) + (0.35 * adjusted_keyword_score)
    
    # If it clearly asks for comparison/tradeoffs, boost complexity
    if comparison_intent:
        final_complex_score += 0.08

    if final_complex_score > simple_score:
        route = "system_2"
        reason = f"Complex score ({final_complex_score:.3f}) exceeded simple score ({simple_score:.3f})"
        if hits:
            reason += f"; matched keywords: {hits}"
    else:
        route = "system_1"
        reason = f"Simple score ({simple_score:.3f}) exceeded complex score ({final_complex_score:.3f})"
        if hits:
            reason += f"; complexity cues present but not strong enough: {hits}"

    confidence = abs(final_complex_score - simple_score)

    return {
        "query": query,
        "route": route,
        "reason": reason,
        "confidence": round(float(confidence), 4),
        "confidence_label": confidence_label(confidence),
        "simple_score": round(float(simple_score), 4),
        "complex_score": round(float(complex_score), 4),
        "keyword_score": round(float(keyword_score), 4),
        "keyword_hits": hits,
        "definition_style": definition_style,
        "comparison_intent": comparison_intent
    }