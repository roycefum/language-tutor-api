# Verb tenses/moods offered per target language for the "Target My Mistakes"
# tense selector — only meaningful for a "verb" list (see list_type on
# vocab_lists). Mirrored on the frontend (a duplicated list, same pattern
# already used for CEFR levels) so the picker doesn't need a network call.
# English, Spanish, French and Portuguese for now — other languages can be added here
# later without touching the generation logic that reads this.
TENSES_BY_LANGUAGE = {
    "Spanish": [
        {"value": "present", "label": "Present (presente)"},
        {"value": "preterite", "label": "Preterite (pretérito)"},
        {"value": "imperfect", "label": "Imperfect (imperfecto)"},
        {"value": "future", "label": "Future (futuro)"},
        {"value": "conditional", "label": "Conditional (condicional)"},
        {"value": "present_subjunctive", "label": "Present Subjunctive (presente de subjuntivo)"},
        {"value": "past_subjunctive", "label": "Past Subjunctive (imperfecto de subjuntivo)"},
        {"value": "present_perfect", "label": "Present Perfect (pretérito perfecto)"},
    ],
    "Portuguese": [
        {"value": "present", "label": "Present (presente)"},
        {"value": "preterite", "label": "Preterite (pretérito perfeito)"},
        {"value": "imperfect", "label": "Imperfect (pretérito imperfeito)"},
        {"value": "pluperfect", "label": "Pluperfect (pretérito mais-que-perfeito)"},
        {"value": "future", "label": "Future (futuro)"},
        {"value": "conditional", "label": "Conditional (condicional)"},
        {"value": "present_subjunctive", "label": "Present Subjunctive (presente do conjuntivo)"},
        {"value": "past_subjunctive", "label": "Past Subjunctive (pretérito imperfeito do conjuntivo)"},
        {"value": "future_subjunctive", "label": "Future Subjunctive (futuro do conjuntivo)"},
        {"value": "personal_infinitive", "label": "Personal Infinitive (infinitivo pessoal)"},
    ],
    "English": [
        {"value": "present_simple", "label": "Present Simple"},
        {"value": "past_simple", "label": "Past Simple"},
        {"value": "future_simple", "label": "Future Simple"},
        {"value": "present_continuous", "label": "Present Continuous"},
        {"value": "past_continuous", "label": "Past Continuous"},
        {"value": "present_perfect", "label": "Present Perfect"},
    ],
    "French": [
        {"value": "present", "label": "Present (présent)"},
        {"value": "passe_compose", "label": "Present Perfect (passé composé)"},
        {"value": "imperfect", "label": "Imperfect (imparfait)"},
        {"value": "future", "label": "Future (futur simple)"},
        {"value": "conditional", "label": "Conditional (conditionnel)"},
        {"value": "present_subjunctive", "label": "Present Subjunctive (subjonctif présent)"},
        {"value": "past_subjunctive", "label": "Past Subjunctive (subjonctif passé)"},
        {"value": "pluperfect", "label": "Pluperfect (plus-que-parfait)"},
    ],
}


def get_tense_label(target_language, tense_value):
    """
    Returns the human-readable label for a tense value (e.g. "preterite" ->
    "Preterite (pretérito)"), used to build the prompt instruction naming
    which tense to conjugate in. Returns None if target_language has no
    tense list or tense_value isn't recognized — the caller should fall
    back to "vary it freely" behavior in that case, not error.
    """
    for tense in TENSES_BY_LANGUAGE.get(target_language, []):
        if tense["value"] == tense_value:
            return tense["label"]
    return None


def get_tense_labels(target_language, tense_values):
    """
    Same as get_tense_label but for a list of tense values (the tense
    selector allows choosing more than one) — resolves each to its label,
    silently dropping any that don't match a known tense for this
    language, in the same order they were given.
    """
    labels = [get_tense_label(target_language, value) for value in tense_values]
    return [label for label in labels if label is not None]
