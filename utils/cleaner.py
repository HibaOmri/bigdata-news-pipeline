import re 
from langdetect import detect

def remove_html_tags(text):
    """Remove any reaining HTML tags from text"""
    clean = re.sub(r'<[^>]+>', '',text)
    return clean.strip()

def normalize_whitespace(text):
    """Replace multiple spaces/newlines with single space"""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def clean_text(text):
    """Apply all cleaning steps"""
    if not text:
        return ""
    text = remove_html_tags(text)
    text = normalize_whitespace(text)
    return text

def detect_language(text):
    """Detect the language of the text"""
    try:
        return detect(text[:500])
    except:
        return "unknown"
    

    

