import re
import json
from collections import defaultdict
import stanza
from difflib import SequenceMatcher
try:
    with open(
        "C:/Users/Admin/PycharmProjects/FinalYearProject/Intellinews/Files/Urdu_Stopwords.json",
        "r", encoding="utf-8"
    ) as f:
        URDU_STOPWORDS = set(json.load(f))
except FileNotFoundError:
    print("❌ Urdu stopwords file not found.")
    URDU_STOPWORDS = set()
except json.JSONDecodeError:
    print("❌ Error decoding Urdu stopwords JSON.")
    URDU_STOPWORDS = set()
except Exception as e:
    print(f"❌ Unexpected error loading stopwords: {e}")
    URDU_STOPWORDS = set()

try:
    nlp = stanza.Pipeline("ur", processors="tokenize,pos,ner", use_gpu=False)
except Exception as e:
    print(f"❌ Error initializing Stanza Urdu pipeline: {e}")
    nlp = None

BEST_POS = {"NOUN", "PROPN", "VERB", "ADJ"}

COMMON_DATE_PHRASES = [
    "آج", "کل", "گزشتہ", "پچھلے", "ہفتے", "مہینے", "سال",
    "منگل", "بدھ", "جمعرات", "جمعہ", "ہفتے کے روز", "دن", "تاریخ"
]

GENERIC_WORDS = {
    "خبریں", "رپورٹ", "معلومات", "جاری", "کہا", "ہے", "تھے", "تھی", "کیے", "کی", "کے",
    "میں", "سے", "اور", "پر", "کے مطابق", "ذرائع", "بتایا", "اعلان", "بیان", "اطلاع",
    "رپورٹنگ", "آج", "کل", "گزشتہ", "پچھلے", "ہفتے", "مہینے", "سال", "منگل", "بدھ",
    "جمعرات", "جمعہ", "ہفتے کے روز", "دن", "تاریخ", "آجکل", "حالیہ", "رواں", "آئندہ",
    "کہ", "یہ", "وہ", "ہیں", "تھا", "تھی", "ہوں", "یا", "لیکن", "نیز", "جبکہ", "ساتھ",
    "بعد", "قبل", "پھر", "بھی", "مگر", "جیسے", "تاکہ", "جس", "کرنا", "دیا", "بتایا",
    "شامل", "آیا", "گیا", "پہنچا", "شروع", "ہوا", "فراہم", "بیان", "کیا", "رکھی",
    "نئی", "پرانی", "بڑی", "چھوٹی", "اہم", "مختلف", "کئی", "سب", "زیادہ", "کم", "بعض",
    "عام", "خصوصی", "بڑے", "چھوٹے", "مخصوص", "متعدد", "تازہ", "موجودہ", "عوام", "لوگ",
    "حکومت", "وزارت", "ادارہ", "ملک", "شہر", "علاقے", "سوشل", "میڈیا", "تعلق", "صورتحال",
    "واقعہ", "واقعات", "کانفرنس", "اجلاس", "پروگرام","ہوگا","نئے"
}


def urdu_keyWords(text: str) -> list:
    """Remove stopwords, punctuation, common date phrases, and generic words."""
    try:
        text = re.sub(r"[^\w\sءاآؤئيئ]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        words = text.split()
        return [w for w in words if w not in URDU_STOPWORDS
                and w not in COMMON_DATE_PHRASES
                and w not in GENERIC_WORDS]
    except Exception as e:
        print(f"❌ Error in urdu_keyWords: {e}")
        return []

def clean_urdu_entity(text: str) -> str:
    try:
        return " ".join(urdu_keyWords(text))
    except Exception as e:
        print(f"❌ Error cleaning entity: {e}")
        return ""

def get_pos_keywords(text: str) -> list:
    if nlp is None:
        return []
    try:
        doc = nlp(text)
        keywords = []
        for sent in doc.sentences:
            for word in sent.words:
                if (word.upos in BEST_POS and
                    word.text not in URDU_STOPWORDS and
                    word.text not in COMMON_DATE_PHRASES and
                    word.text not in GENERIC_WORDS):
                    keywords.append(word.text)
        return list(set(keywords))
    except Exception as e:
        print(f"❌ Error extracting POS keywords: {e}")
        return []

ner_tags = ["PERSON", "LOCATION", "ORGANIZATION", "DESIGNATION"]
ner_entities_dict = defaultdict(list)

try:
    with open("uner.txt", "r", encoding="utf-16") as f:
        annotated_text = f.read()
    for tag in ner_tags:
        matches = re.findall(f"<{tag}>(.*?)</{tag}>", annotated_text)
        for match in matches:
            cleaned = clean_urdu_entity(match)
            if cleaned:
                ner_entities_dict[tag].append(cleaned)
except FileNotFoundError:
    print("❌ NER annotated file not found.")
except Exception as e:
    print(f"❌ Error loading NER entities: {e}")

def clean_keywords(keywords, similarity_threshold=0.75):
    try:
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
    except Exception as e:
        print(f"❌ Error cleaning keywords: {e}")
        return []


def ExtractUrduKeywords(text):
    try:

        pos_keywords = get_pos_keywords(text)
        matched_entities = set()
        for tag, entities in ner_entities_dict.items():
            for entity in entities:
                if entity in text:
                    matched_entities.add(entity)

        merged_keywords = set(pos_keywords)
        for entity in matched_entities:
            entity_words = entity.split()
            merged_keywords -= set(entity_words)
            merged_keywords.add(entity)

        merged_keywords = clean_keywords(list(merged_keywords))

        keywords = [kw for kw in merged_keywords if kw not in GENERIC_WORDS and len(kw) > 2]
        return keywords
    except Exception as e:
        print(f"❌ Error extracting Urdu keywords: {e}")
        return []