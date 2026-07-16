"""
nlp_processor.py
-----------------
Lightweight NLP post-processing for raw speech-to-text output.

These functions apply simple, dependency-free NLP techniques to
improve the readability and accuracy of transcribed text:

- Filler-word removal (um, uh, like, you know, etc.)
- Sentence capitalization
- Basic punctuation normalization
- Whitespace cleanup
- Simple keyword extraction (for optional summaries/tags)
"""

import re

# Common speech disfluencies / filler words to strip out
FILLER_WORDS = {
    "um", "uh", "uhh", "umm", "erm", "ah", "hmm",
    "like", "you know", "i mean", "sort of", "kind of", "basically",
}

# Very small stop-word list used only for keyword extraction
STOP_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "am", "be", "been",
    "to", "of", "in", "on", "at", "for", "and", "or", "but", "so",
    "it", "this", "that", "with", "as", "i", "you", "he", "she", "we",
    "they", "my", "your", "our", "their", "do", "does", "did",
}


def remove_filler_words(text: str) -> str:
    """Remove common filler words/phrases from the transcript."""
    pattern = r"\b(" + "|".join(re.escape(w) for w in sorted(FILLER_WORDS, key=len, reverse=True)) + r")\b"
    cleaned = re.sub(pattern, "", text, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def normalize_whitespace(text: str) -> str:
    """Collapse extra whitespace and trim the string."""
    return re.sub(r"\s+", " ", text).strip()


def capitalize_sentences(text: str) -> str:
    """Capitalize the first letter of each sentence."""
    if not text:
        return text
    sentences = re.split(r"([.!?]\s*)", text)
    result = []
    for chunk in sentences:
        if chunk and chunk[0].isalpha():
            chunk = chunk[0].upper() + chunk[1:]
        result.append(chunk)
    return "".join(result).strip()


def ensure_terminal_punctuation(text: str) -> str:
    """Add a period at the end of the transcript if missing."""
    if text and text[-1] not in ".!?":
        text += "."
    return text


def extract_keywords(text: str, top_n: int = 5) -> list:
    """Return the most frequent non-stopword tokens as simple keywords."""
    words = re.findall(r"[a-zA-Z']+", text.lower())
    freq = {}
    for w in words:
        if w not in STOP_WORDS and len(w) > 2:
            freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
    return [word for word, _ in ranked[:top_n]]


def clean_transcript(raw_text: str) -> str:
    """
    Full NLP cleanup pipeline applied to raw speech-recognition output.

    Steps:
      1. Remove filler words
      2. Normalize whitespace
      3. Capitalize sentences
      4. Add terminal punctuation
    """
    text = remove_filler_words(raw_text)
    text = normalize_whitespace(text)
    text = capitalize_sentences(text)
    text = ensure_terminal_punctuation(text)
    return text


if __name__ == "__main__":
    sample = "um so like i went to the store you know and uh bought some milk"
    print("Raw:  ", sample)
    print("Clean:", clean_transcript(sample))
    print("Keywords:", extract_keywords(sample))
