import spacy
from difflib import SequenceMatcher
import json

nlp = spacy.load("en_core_web_sm")
BEST_POS = {"NOUN", "PROPN", "VERB", "ADJ"}
ENTITY_LABELS = {
    "PERSON", "NORP", "FAC", "ORG", "GPE", "LOC",
    "PRODUCT", "EVENT", "WORK_OF_ART", "LAW", "LANGUAGE",
    "PERCENT", "MONEY", "QUANTITY"
}

path = "C:/Users/Admin/PycharmProjects/FinalYearProject/Intellinews/Files/common_date_phrases.json"
with open(path, "r", encoding="utf-8") as f:
    common_date_phrases = set(json.load(f)["COMMON_DATE_PHRASES"])

NEWS_STOPWORDS = {
    "news", "latest", "today", "update", "breaking",
    "article", "story", "press", "reporting", "headlines",
    "bulletin", "media", "coverage", "report"
}

ALL_STOPWORDS = common_date_phrases.union(NEWS_STOPWORDS)


def extract_english_keywords(text):
    doc = nlp(text)

    # Extract named entities first
    entities = [
        ent.text.strip()
        for ent in doc.ents
        if ent.label_ in ENTITY_LABELS
    ]

    keywords = [
        token.lemma_.lower()
        for token in doc
        if token.pos_ in BEST_POS
           and not token.is_stop
           and token.is_alpha
    ]

    # Combine entities + keywords
    keywords = list(set(entities + keywords))

    # Filter out all stopwords (dates + news words)
    filtered_keywords = [
        kw for kw in keywords
        if kw.lower() not in ALL_STOPWORDS
        and not any(stop_word in kw.lower() for stop_word in ALL_STOPWORDS)
    ]

    return filtered_keywords


def clean_keywords(keywords, similarity_threshold=0.75):
    """Remove duplicates and near-similar keywords."""
    keywords = list(set([kw.strip() for kw in keywords if kw.strip()]))
    final = []
    for kw in sorted(keywords, key=len, reverse=True):
        if any(
                kw.lower() in existing.lower() or
                SequenceMatcher(None, kw.lower(), existing.lower()).ratio() > similarity_threshold
                for existing in final
        ):
            continue
        final.append(kw)
    return final


def separate_verbs(keywords):
    verbs = []
    others = []

    doc = nlp(" ".join(keywords))  # process all keywords at once

    for token in doc:
        word = token.text.strip()
        if not word:
            continue

        if token.pos_ == "VERB":
            verbs.append(word)
        else:
            others.append(word)

    return verbs, others
