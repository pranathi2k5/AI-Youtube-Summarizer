import math
import re
from collections import Counter

print("Loading Lightning-Fast QA Module (TF-IDF Search)...")

def get_answer(question: str, context: str) -> str:
    """
    Returns the most relevant sentence from the transcript 
    that answers the user's question using term-overlap scoring.
    """
    if not context or not question:
        return "Please provide both a question and a video transcript."
        
    # Basic English stopwords
    STOPWORDS = {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to",
        "for", "of", "with", "by", "from", "is", "are", "was", "were",
        "be", "been", "being", "have", "has", "had", "do", "does", "did",
        "will", "would", "could", "should", "may", "might", "shall",
        "that", "this", "these", "those", "it", "its", "i", "we", "you",
        "he", "she", "they", "them", "their", "our", "your", "my", "his",
        "her", "so", "if", "as", "not", "no", "what", "which", "who", "whom",
        "how", "when", "where", "then", "than", "also", "just", "can",
        "why", "is", "it", "tell", "me", "about"
    }

    def tokenize(s: str):
        return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOPWORDS]

    q_words = set(tokenize(question))
    if not q_words:
        # Fallback if question is only stopwords
        q_words = set(re.findall(r"[a-z0-9]+", question.lower()))

    # Split context into sentences
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", context)]
    sentences = [s for s in sentences if len(s.split()) > 3]

    if not sentences:
        return "No sentences found in context."

    best_score = -1.0
    best_sentence = "I couldn't find a clear answer."

    for sent in sentences:
        s_words = tokenize(sent)
        if not s_words:
            continue
            
        # Count overlapping terms
        overlap = len(q_words.intersection(s_words))
        
        # Normalize by length to prevent extremely long sentences from arbitrarily winning
        # Using square root creates a fair balance for varying sentence lengths.
        score = overlap / math.sqrt(len(s_words))
        
        if score > best_score and overlap > 0:
            best_score = score
            best_sentence = sent

    if best_score <= 0.0:
        return "I'm sorry, I couldn't find a directly relevant sentence in the transcript."
        
    return best_sentence
