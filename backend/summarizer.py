"""
Wikipedia-augmented summarizer — 100% local, zero API keys.

Pipeline per chunk:
1. YAKE extracts top keywords from the transcript
2. Wikipedia API fetches article intros for those keywords
3. Transcript + Wikipedia content are merged into an enriched document
4. sumy LexRank picks the most informative sentences from that document
5. Results are translated if needed (via deep-translator, no key)
"""

import re
import yake
import wikipedia
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lex_rank import LexRankSummarizer
from sumy.nlp.stemmers import Stemmer
from sumy.utils import get_stop_words

from translator import translate_text

wikipedia.set_lang("en")
_SUMY_LANG = "english"


# ─── Keyword Extraction ───────────────────────────────────────────────────────

def _extract_keywords(text: str, top_n: int = 5) -> list[str]:
    """Use YAKE to pull out the most important keyphrases from the transcript."""
    kw_extractor = yake.KeywordExtractor(
        lan="en",
        n=3,          # up to 3-word phrases
        dedupLim=0.7,
        top=top_n,
        features=None
    )
    keywords = kw_extractor.extract_keywords(text)
    # YAKE returns (keyword, score) — lower score = more important
    return [kw for kw, _ in keywords]


# ─── Wikipedia Enrichment ─────────────────────────────────────────────────────

def _fetch_wikipedia(keyword: str, sentences: int = 5) -> str:
    """
    Fetch the intro section of the best-matching Wikipedia article.
    Returns empty string if nothing is found or disambiguation fails.
    """
    try:
        summary = wikipedia.summary(keyword, sentences=sentences, auto_suggest=True)
        return summary
    except wikipedia.exceptions.DisambiguationError as e:
        # Try the first option in the disambiguation list
        try:
            return wikipedia.summary(e.options[0], sentences=sentences)
        except Exception:
            return ""
    except Exception:
        return ""


def _build_enriched_text(transcript: str, keywords: list[str]) -> str:
    """
    Combine transcript with Wikipedia article intros for detected keywords.
    Wikipedia content is appended as clearly labelled sections.
    """
    sections = [f"VIDEO TRANSCRIPT:\n{transcript}"]

    seen = set()
    for kw in keywords:
        kw_lower = kw.lower()
        if kw_lower in seen:
            continue
        seen.add(kw_lower)

        wiki_text = _fetch_wikipedia(kw)
        if wiki_text and len(wiki_text) > 100:
            sections.append(f"BACKGROUND — {kw.upper()}:\n{wiki_text}")

    return "\n\n".join(sections)


# ─── LexRank Summarization ────────────────────────────────────────────────────

def _lexrank_sentences(text: str, count: int) -> list[str]:
    """Run LexRank on the enriched text and return top `count` sentences."""
    parser = PlaintextParser.from_string(text, Tokenizer(_SUMY_LANG))
    stemmer = Stemmer(_SUMY_LANG)
    summarizer = LexRankSummarizer(stemmer)
    summarizer.stop_words = get_stop_words(_SUMY_LANG)
    return [str(s) for s in summarizer(parser.document, count)]


def _make_heading(keywords: list[str], sentences: list[str]) -> str:
    """Build a concise heading from the top keyword or first sentence."""
    if keywords:
        # Capitalise top keyword as heading
        heading = keywords[0].title()
        return heading if len(heading) <= 60 else heading[:60].rstrip() + "…"
    if sentences:
        words = sentences[0].split()[:8]
        return " ".join(words).rstrip(".,;:!?")
    return "Video Summary"


# ─── Public API ───────────────────────────────────────────────────────────────

def generate_summary_for_chunk(text_chunk: str, language: str, length_preference: str) -> dict:
    """
    Full Wikipedia-augmented summary for one transcript chunk.
    Returns {'heading': str, 'points': list[str]}.
    No API keys required.
    """
    if length_preference.lower() == "short":
        bullet_count = 2
    elif length_preference.lower() == "long":
        bullet_count = 8
    else:
        bullet_count = 5

    # Step 1 — Extract keywords
    keywords = _extract_keywords(text_chunk, top_n=5)
    print(f"Keywords detected: {keywords}")

    # Step 2/3 — Execute LexRank strictly on the actual video transcript.
    # (Wikipedia augmentation removed as it caused unrelated articles to dominate the summary points).
    sentences = _lexrank_sentences(text_chunk, bullet_count + 1)

    if not sentences:
        return {"heading": "No Content", "points": ["Could not extract a summary."]}

    heading_en = _make_heading(keywords, sentences)
    points_en = sentences[:bullet_count]

    # Step 4 — Translate if needed
    if language.lower() in ("hindi", "telugu"):
        try:
            heading = translate_text(heading_en, language)
            points = [translate_text(p, language) for p in points_en]
        except Exception:
            heading, points = heading_en, list(points_en)
    else:
        heading, points = heading_en, list(points_en)

    return {
        "heading": heading,
        "points": points if points else ["No key points found."]
    }

def generate_overall_summary(all_points: list[str], language: str, length_preference: str) -> dict:
    """
    Produce a final "Executive Summary" (Reduce step) over all extracted points from chunks.
    No API keys required.
    """
    if not all_points:
        return {"heading": "Overall Summary", "points": ["No key points to summarize."]}

    if length_preference.lower() == "short":
        bullet_count = 2
    elif length_preference.lower() == "long":
        bullet_count = 8
    else:
        bullet_count = 5

    # Combine all chunk points into a cohesive text document for the reduce step
    combined_text = " ".join(all_points)

    # LexRank exactly like the chunk processing
    sentences = _lexrank_sentences(combined_text, bullet_count + 1)

    heading_en = "Overall Executive Summary"
    if not sentences:
        points_en = []
    else:
        points_en = sentences[:bullet_count]

    # Translate if needed
    if language.lower() in ("hindi", "telugu"):
        try:
            heading = translate_text(heading_en, language)
            points = [translate_text(p, language) for p in points_en]
        except Exception:
            heading, points = heading_en, list(points_en)
    else:
        heading, points = heading_en, list(points_en)

    return {
        "heading": heading,
        "points": points if points else ["No overarching summary available."]
    }
