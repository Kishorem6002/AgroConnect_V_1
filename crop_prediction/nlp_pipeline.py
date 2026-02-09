from langdetect import detect
from deep_translator import GoogleTranslator

LANG_CODE_MAP = {
    "en": "english",
    "ta": "tamil",
    "te": "telugu",
    "hi": "hindi",
    "ml": "malayalam",
    "kn": "kannada"
}

def detect_language(text):
    try:
        return detect(text)
    except:
        return "en"

def translate_to_english(text):
    src_lang_code = detect_language(text)
    src_lang = LANG_CODE_MAP.get(src_lang_code, "english")
    try:
        return GoogleTranslator(source=src_lang, target="english").translate(text)
    except:
        return text
