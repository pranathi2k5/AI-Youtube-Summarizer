"""
Translation using deep-translator (wraps Google Translate's public endpoint).
Zero API key required. Works offline for English (passthrough), internet needed for Hindi/Telugu.
"""

from deep_translator import GoogleTranslator


def translate_text(text: str, target_language: str) -> str:
    """
    Translates text to the target language using Google Translate (no API key).
    Falls back to original text on error.
    """
    lang_map = {
        "hindi": "hi",
        "telugu": "te",
        "english": "en",
    }

    target_code = lang_map.get(target_language.lower(), "en")

    if target_code == "en":
        return text  # no translation needed

    try:
        # deep-translator splits long texts automatically
        translated = GoogleTranslator(source="en", target=target_code).translate(text)
        return translated or text
    except Exception:
        return text  # fallback to English on error
