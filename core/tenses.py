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


# Pairs of tenses a learner has to tell apart by meaning (not by a trigger
# word), so "choose the tense" quizzes make sense for them. Keyed by language
# because the tense values differ; the generation logic itself knows no
# language. A mood contrast (a subjunctive tense against any other tense) is
# always allowed and is not listed here. Mirrored in the app's types.ts.
CONTRAST_PAIRS = {
    "Spanish": [("preterite", "imperfect")],
    "Portuguese": [("preterite", "imperfect")],
    "French": [("passe_compose", "imperfect")],
}


def can_choose_tense(target_language, tense_values):
    """True if the selection holds a mood contrast or a listed contrast pair."""
    values = set(tense_values)
    if any(v.endswith("_subjunctive") for v in values) and any(not v.endswith("_subjunctive") for v in values):
        return True
    return any(a in values and b in values for a, b in CONTRAST_PAIRS.get(target_language, []))


# What can pin a tense down in a contrast pair, described as meaning (never as
# words of any language). Only the clear-cut kinds are listed: measured runs
# showed that habits ("always ..."), two simultaneous actions and plain states
# often allow the other tense too, so they are left out on purpose. One is
# dealt to each question of the pair, and ONLY for the pair: single tenses
# and other combinations are written freely.
CUE_TYPES = {
    "preterite": [
        "a single event completed at a stated or implied point (it happened and was over)",
        "an action that suddenly interrupts something already going on, set up in a first sentence",
        "one step in a sequence of events told in order",
        "an action with a stated start, end or total duration that is now finished",
        "a reaction or change that happened at one moment (a decision, a discovery, a realisation)",
    ],
    "imperfect": [
        "an action already in progress when a different event, named in the same sentence or the next, interrupts it",
        "an action in progress at a precise past moment named in the sentence, which another named event then interrupts",
        "what someone was like or used to do during a stated stage of their childhood or youth",
    ],
}
CUE_TYPES["passe_compose"] = CUE_TYPES["preterite"]
