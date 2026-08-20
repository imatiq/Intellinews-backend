from spellchecker import SpellChecker

spell = SpellChecker(language='en')

while True:
    text = input("Enter Text: ").strip()
    if not text:
        break

    words = text.split()
    misspelled = spell.unknown(words)  # returns a set of unknown/fuzzy words

    print("Fuzzy/misspelled words:", misspelled)

    # Get suggestions for each misspelled word
    suggestions = {word: spell.correction(word) for word in misspelled}
    if suggestions:
        print("Suggestions:", suggestions)

    print()
