from datetime import timedelta, datetime
import dateparser
import re

def extract_dates(text):
    text_lower = text.lower()
    now = datetime.now()
    fmt = lambda dt: dt.strftime("%Y-%m-%d")

    # Single fixed phrases
    if "today" in text_lower or "آج" in text_lower:
        return {"date": fmt(now)}
    if "yesterday" in text_lower or "کل" in text_lower:
        return {"date": fmt(now - timedelta(days=1))}
    if "tomorrow" in text_lower:
        return {"date": fmt(now + timedelta(days=1))}
    if any(w in text_lower for w in ["last week", "گزشتہ ہفتہ", "پچھلے ہفتے"]):
        return {"from": fmt(now - timedelta(days=7)), "to": fmt(now)}
    if any(w in text_lower for w in ["last month", "گزشتہ مہینہ", "پچھلے مہینے"]):
        return {"from": fmt(now - timedelta(days=30)), "to": fmt(now)}
    if any(w in text_lower for w in ["last year", "گزشتہ سال", "پچھلے سال"]):
        return {"from": fmt(now - timedelta(days=365)), "to": fmt(now)}

    # Numeric ranges: years or months
    match = re.search(r"(last|previous|پچھلے)\s+(\d+)\s+(year|years|month|months|day|days|سال|مہینہ|مہینے|دن|دنوں)", text_lower)
    if match:
        _, num, unit = match.groups()
        num = int(num)
        if "year" in unit or "سال" in unit:
            return {"from": fmt(now - timedelta(days=365 * num)), "to": fmt(now)}
        if "month" in unit or "مہینہ" in unit or "مہینے" in unit:
            return {"from": fmt(now - timedelta(days=30 * num)), "to": fmt(now)}
        if "day" in unit or "دن" in unit or "دنوں" in unit:
            return {"from": fmt(now - timedelta(days=num)), "to": fmt(now)}

    # Month names
    month_map = {
        "جنوری": 1, "فروری": 2, "مارچ": 3, "اپریل": 4, "مئی": 5, "جون": 6,
        "جولائی": 7, "اگست": 8, "ستمبر": 9, "اکتوبر": 10, "نومبر": 11, "دسمبر": 12,
        "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
        "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12
    }

    match = re.search(r"([a-zA-Z\u0600-\u06FF]+)\s+(\d{4})", text_lower)
    if match:
        m_text, year = match.groups()
        year = int(year)
        for m_name, m_num in month_map.items():
            if m_name in m_text:
                start = datetime(year, m_num, 1)
                end = datetime(year, m_num, 28) + timedelta(days=4)
                end = end - timedelta(days=end.day)
                return {"from": fmt(start), "to": fmt(end)}

    # Between months
    match = re.search(r"(between|درمیان)\s+([a-zA-Z\u0600-\u06FF]+)\s+(and|اور)\s+([a-zA-Z\u0600-\u06FF]+)", text_lower)
    if match:
        _, m1, _, m2 = match.groups()
        start = end = None
        for m_name, m_num in month_map.items():
            if m_name in m1:
                start = datetime(now.year, m_num, 1)
            if m_name in m2:
                if m_num == 12:
                    end = datetime(now.year, 12, 31)
                else:
                    next_month = datetime(now.year, m_num + 1, 1)
                    end = next_month - timedelta(days=1)
        if start and end:
            return {"from": fmt(start), "to": fmt(end)}

    # Fallback to dateparser
    parsed = dateparser.parse(text, settings={"PREFER_DATES_FROM": "past"})
    if parsed:
        return {"date": fmt(parsed)}

    return None

