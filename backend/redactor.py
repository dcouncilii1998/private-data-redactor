import re

import spacy

nlp = spacy.load("en_core_web_sm")


def passes_luhn(value):
    digits = [int(c) for c in value if c.isdigit()]
    total = 0
    for i, digit in enumerate(reversed(digits)):
        if i % 2:
            digit = digit * 2 - 9 if digit > 4 else digit * 2
        total += digit
    return total % 10 == 0


# Checked in this order, so an earlier match wins when two overlap
PATTERNS = [
    ("EMAIL", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", None),
    ("CARD", r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)", passes_luhn),
    ("PHONE", r"(?<![\w-])(?:\+?1[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]?\d{3}[ .-]?\d{4}(?!\d)", None),
    ("SIN", r"(?<!\d)\d{3}[ -]?\d{3}[ -]?\d{3}(?!\d)", passes_luhn),
    ("POSTAL CODE", r"\b[A-Za-z]\d[A-Za-z][ -]?\d[A-Za-z]\d\b", None),
    (
        "ADDRESS",
        r"\b\d{1,5}[ \t]+(?:[A-Z][\w'.-]*[ \t]+){1,4}"
        r"(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Boulevard|Blvd|Crescent|Lane|Way|Court|Place)\b",
        None,
    ),
]


def find_entities(text):
    found = []

    def add(start, end, label):
        if all(end <= s or start >= e for s, e, _ in found):
            found.append((start, end, label))

    for label, pattern, is_valid in PATTERNS:
        for match in re.finditer(pattern, text):
            if is_valid is None or is_valid(match.group()):
                add(match.start(), match.end(), label)

    offset = 0
    for line in text.splitlines(keepends=True):
        for ent in nlp(line).ents:
            if ent.label_ == "PERSON":
                name = ent.text.rstrip().removesuffix("'s").removesuffix("\u2019s")
                start = offset + ent.start_char
                add(start, start + len(name), "NAME")
        offset += len(line)

    return sorted(found)


def redact(text):
    segments = []
    position = 0
    for start, end, label in find_entities(text):
        if start > position:
            segments.append({"text": text[position:start], "label": None})
        segments.append({"text": "", "label": label})
        position = end
    if position < len(text):
        segments.append({"text": text[position:], "label": None})
    return segments