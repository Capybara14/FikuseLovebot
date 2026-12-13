import re
import pymorphy3

morph = pymorphy3.MorphAnalyzer()

_GENDERS = {"Мужской": "masc", "Женский": "femn"}
_PRONOUNS = {
    "masc": {"она": "он", "её": "его", "ее": "его", "ей": "ему", "ней": "нём"},
    "femn": {"он": "она", "его": "её", "ему": "ей", "нём": "ней", "нем": "ней"},
}


def gender_match_text(text: str, gender: str | None) -> str:
    target = _GENDERS.get(gender)
    if not text or not target:
        return text

    text = re.sub(r"\((?:а|е[ёе]|ей|лась|ла)\)", "", text, flags=re.IGNORECASE)
    pronouns = _PRONOUNS[target]
    tokens = re.split(r"([а-яёА-ЯЁ]+)", text)

    for i, word in enumerate(tokens):
        if not word.isalpha():
            continue

        lower = word.lower()
        if lower in pronouns:
            new_word = pronouns[lower]
        else:
            parsed = morph.parse(word)[0]
            pos = parsed.tag.POS
            is_past_verb = pos == "VERB" and "past" in parsed.tag and "sing" in parsed.tag
            is_short = pos in {"ADJS", "PRTS"} and "sing" in parsed.tag
            if not (is_past_verb or is_short) or target in parsed.tag:
                continue
            inflected = parsed.inflect({target})
            if not inflected:
                continue
            new_word = inflected.word

        if word.isupper():
            tokens[i] = new_word.upper()
        elif word[0].isupper():
            tokens[i] = new_word.capitalize()
        else:
            tokens[i] = new_word

    return "".join(tokens)
