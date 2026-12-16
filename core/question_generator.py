import json
import random
import re
from google import genai
from google.genai import types
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import List
from data.models import Question,QuestionBatch,PatternAnalysis,GeneratedBatch
from core.exceptions import GeminiAPIError
from core.cefr import get_cefr_guidance, DEFAULT_CEFR_LEVEL
from core.tenses import get_tense_labels, TENSES_BY_LANGUAGE, can_choose_tense, CUE_TYPES, CONTRAST_PAIRS
from core.varieties import get_variety_instruction

load_dotenv()
client = genai.Client()

# Fill-in-the-blank questions need a model that fits the required answer into
# a natural sentence. The cheaper flash-lite model repeatedly forced it into a
# sentence where it didn't fit: about 1 in 17 verb questions (e.g. "mi abuelo
# era cuentos" for ser) and 3 of 29 on a harder vocab set (e.g. "van a ___ del
# buen tiempo" for "depender de"). This model had none in 200 reviewed verb
# questions across four tenses and none in 60 vocab questions (see
# tools/review_questions.py). Low thinking keeps the cost down: the default
# thinking level billed roughly 1,400 extra output tokens per batch of five.
# Flip mode (a plain comprehension prompt) hasn't been tested on it and stays
# on the cheaper model.
QUESTION_MODEL = "gemini-3.8-flash"
FLIP_QUESTION_MODEL = "gemini-3.5-flash-lite"

# Gemini's structured JSON output occasionally corrupts an accented
# character into a literal "#XXXX" sequence instead of the real character
# (e.g. "después" -> "Despu#00e9s", "jardín" -> "jard#00edn") — looks like a
# malformed unicode escape the model emits at a low rate. "#" followed by
# exactly 4 hex digits doesn't occur in real question text otherwise, so
# repairing it back to the intended character is safe.
_MOJIBAKE_ESCAPE_RE = re.compile(r"#([0-9a-fA-F]{4})")


def _repair_mojibake_escapes(text):
    return _MOJIBAKE_ESCAPE_RE.sub(lambda m: chr(int(m.group(1), 16)), text)


def _repair_question(question):
    question.question_text = _repair_mojibake_escapes(question.question_text)
    question.correct_answer = _repair_mojibake_escapes(question.correct_answer)
    return question


# Catches the modal-verb self-collision failure mode (e.g. "j'ai dû ___ de
# l'argent. (devoir)" with correct_answer "dû") — the answer word/phrase
# shouldn't appear anywhere in the sentence outside the blank it belongs in.
# Word-boundary matching avoids false positives from short answers that are
# substrings of unrelated words (e.g. "es" inside "esos").
_TRAILING_PAREN_RE = re.compile(r"\([^)]*\)\s*$")


def _answer_duplicated_in_sentence(question):
    sentence = _TRAILING_PAREN_RE.sub("", question.question_text)
    sentence = sentence.replace("_____", " ")
    answer = question.correct_answer.strip()
    if not answer:
        return False
    return re.search(rf"\b{re.escape(answer)}\b", sentence, re.IGNORECASE) is not None


# A pair counts as a VERB pair by the same rule the prompt itself uses:
# either side starting with "to " (e.g. "to walk"). Mirrors the prompt's own
# "Verb conjugation" section — kept in sync with it by hand, not derived
# from it, so a future prompt wording change needs both updated.
def _verb_infinitive(pair):
    target = pair["target word"].strip()
    return target[3:].strip() if target.lower().startswith("to ") else target


# Two mechanical checks on top of the model actually following its own
# verb-prompt instructions (steps 3 and 4) — both feed the same per-pair
# retry below rather than being patched after the fact: the infinitive
# check can't be safely auto-corrected (conjugating a verb ourselves would
# need real grammar knowledge we don't have in code), and the parenthetical,
# even though it could be appended as text, is retried too so a batch never
# ends up with a blindly-appended infinitive next to one the model already
# wrote wrong. Only meaningful for a Verb list — the caller gates on
# list_type, since a Vocab list's pair legitimately answers with the bare
# infinitive and has no parenthetical at all; that's correct there, not a
# bug.
def _verb_answer_is_bare_infinitive(question, pair):
    infinitive = _verb_infinitive(pair).lower()
    answer = question.correct_answer.strip().lower()
    return bool(infinitive) and answer == infinitive


def _verb_parenthetical_missing(question):
    return _TRAILING_PAREN_RE.search(question.question_text) is None


# The model reports which tense its own answer is actually in (see step 6 of
# the verb prompt); if that isn't one of the tenses the learner asked for,
# the question is off-request — e.g. an "Anoche, mis abuelos ___" preterite
# question in an Imperfect-only quiz — and gets regenerated. Only fires when
# a tense was actually reported: a missing report isn't treated as a
# mismatch, so it can't cause endless retries.
def _verb_tense_mismatch(question, verb_tenses):
    return bool(verb_tenses) and bool(question.tense) and question.tense not in verb_tenses


# With several tenses selected, the code (not the model) decides which tense
# each question is in: the tenses are repeated to fill the batch and shuffled,
# so every selected tense gets a near-equal share and the model never drifts
# to its favourites (present and future). The assignment is by position — one
# entry per pair, in the same order as the pairs.
def _assign_tenses(count, tense_values):
    sequence = (tense_values * (count // len(tense_values) + 1))[:count]
    random.shuffle(sequence)
    return sequence


# Left to itself the model writes every verb question in the same few shapes
# ("Ayer por la tarde, ...", "Cuando éramos pequeños, ...", "El profesor nos
# pidió que ..."): telling it to vary did not help, because the habit is
# stronger than the instruction. So the variety is assigned in code, like the
# tenses are: each pair gets a sentence shape and a setting picked at random,
# no repeats until the lists run out. Both lists describe structure and
# situation in plain English principles, never words of any one language, so
# they work for every target language.
SENTENCE_SHAPES = [
    # Most shapes use a "companion verb": a second verb, already conjugated and
    # visible in the sentence, whose tense relates naturally to the blank's
    # (a background situation and the event that happens in it or interrupts
    # it; a main verb that triggers a mood). That relationship is how people
    # really signal a tense, and it leaves far fewer sentences where two
    # tenses fit than a bare time word does.
    "a companion verb in a clause BEFORE the blank: it sets up the situation, then the blank follows",
    "a companion verb in a clause AFTER the blank, so the blank comes first and the companion explains it",
    "two clauses joined by a connector (such as but, because, so, while, when, and then), the companion in one and the blank in the other",
    "two short sentences: the first contains the companion verb and sets the scene, the second contains the blank",
    "a line of dialogue: the speaker's own sentence contains both the companion verb and the blank",
    "a question put to someone, containing a companion verb that sets up the context for the blank",
    "a main clause whose companion verb governs the blank (for example a verb of wishing, asking, doubting or feeling that is followed by the blank)",
    "starts with a time or condition phrase that signals the tense, then the main clause",
]
SENTENCE_SETTINGS = [
    "home and family", "work or an office", "school or study", "travel or a trip", "shopping",
    "a restaurant or cooking", "health or the doctor", "sport or a hobby", "friends and a night out",
    "the city and getting around", "nature, countryside or weather", "technology or the news",
]


def _assign_variety(count):
    def deal(options):
        pool = []
        while len(pool) < count:
            round_ = options[:]
            random.shuffle(round_)
            pool.extend(round_)
        return pool[:count]
    return list(zip(deal(SENTENCE_SHAPES), deal(SENTENCE_SETTINGS)))


# "Choose the tense" quizzes: the model reports any OTHER selected tense that
# would also be a correct completion of its sentence. Any such tense means two
# answers are right, so the question is regenerated. Ignores tenses that
# aren't in the selection and the assigned one itself.
def _other_tenses_that_fit(question, selected_tenses, assigned_tense):
    return [t for t in (question.other_tenses_that_fit or []) if t in selected_tenses and t != assigned_tense]

# A grammar word (pronoun, preposition, conjunction, ...) only has one correct
# form because of what surrounds the blank, so the question needs context —
# usually an earlier clause or sentence naming the referent or the relationship
# being expressed. This only checks that SOME context exists, and only by
# counting words and sentence marks, so it knows nothing about any language:
# enough words before the blank, or a second sentence after an early blank
# (e.g. a short question followed by its answer). A blank at the very start of
# a lone one-clause sentence fails.
_BLANK_RE = re.compile(r"_{2,}")
_MIN_WORDS_BEFORE_BLANK = 3


def _grammar_missing_context(question):
    text = question.question_text
    blank = _BLANK_RE.search(text)
    if blank is None:
        return False  # no blank at all is a different failure; don't retry on it here
    if len(re.findall(r"\w+", text[: blank.start()])) >= _MIN_WORDS_BEFORE_BLANK:
        return False
    return re.search(r"[.!?]\s+\S", text) is None


def question_generator (source_term: str, target_term: str, source_language: str, target_language:str) -> Question:

    prompt = f""" {source_term} is the source term in the {source_language}. This is the language that the user already knows.
                {target_term} is the target term in the {target_language}. This is the language that the user is learning.
                Write a fill in the blanks language quiz type question using a translation of {source_term} from {source_language}.
                This question is meant to test how well the user knows the {target_term}. The sentence must include a specific descriptive detail or defining clue about {target_term} 
                so that it is the only word that could logically complete the sentence — not a generic statement 
                that many different words could equally complete.
                Here are examples of well-constrained questions:

                Situational/scenario-based (like the math exam one): "Este examen de matemáticas es muy ___, no entiendo nada." → difícil
                Cause-and-effect/reasoning-based: "Como no dormí anoche, hoy me siento muy ___." (Since I didn't sleep last night, today I feel very ___.) → cansado (tired)
                Comparison-based: "A diferencia de mi hermano, que es muy alto, yo soy bastante ___." (Unlike my brother, who is very tall, I am quite ___.) → bajo (short)

                Here are some bad exmaples:
                Too generic: "Mi ___ es muy grande." → fails because many nouns fit
                Definitional: "A standalone residential building where a family lives is a ___." → fails because it defines the word instead of using it naturally
                Leaks the answer: "My parents bought me a big furry ___. (perro)" → fails because the parenthetical directly reveals the translation

                Now write a similar question for: {target_term}
                The question should be a natural sentence phrased to test the user's knowledge of {target_language}
                Do NOT write the question as a dictionary-style definition of {target_term}. 
                The sentence should use the word naturally, in a realistic situation or context, 
                not describe or define what the word means.
                Use "_____" to mark where the blank goes. The blank is the {target_term}
                Do not use {source_term} in the question text.



            """

    


    try: 
        response = client.models.generate_content(
        model = "gemini-3.6-flash",
        contents = prompt,
        config = types.GenerateContentConfig(
            response_mime_type= "application/json",
            response_schema= Question

        )
    )

    except Exception as e:
        raise GeminiAPIError(f"question_generator failed: {e}") from e


    return _repair_question(response.parsed)


def generate_question_batch (pairs:list[dict], source_language: str, target_language:str,batch_size:int, level:str = DEFAULT_CEFR_LEVEL, verb_tenses: list[str] | None = None, flip: bool = False, focus: str | None = None, list_type: str = "vocab", verb_mode: str = "conjugate", _assigned_tenses: list[str] | None = None, _retries_left: int = 4) -> QuestionBatch:

    cefr_guidance = get_cefr_guidance(level)
    # Every tense value valid for this language, not just the requested ones
    # — the model reports what it actually wrote from this full list, so a
    # question that drifted out of the requested tense can be caught
    # (see _verb_tense_mismatch) instead of being forced to echo the one
    # value it was asked for.
    all_tense_values = [tense["value"] for tense in TENSES_BY_LANGUAGE.get(target_language, [])]
    # One tense selected behaves like the old "specific tense" mode; more
    # than one behaves like the old "Mixed" mode (which used to mean ALL
    # tenses, unconditionally) — both are really the same instruction,
    # "conjugate within this set," just with a set of size 1 or more, so
    # there's no need for them to be two separate code paths.
    valid_tenses = [value for value in (verb_tenses or []) if value in all_tense_values]
    # Offered for a mood contrast (a governing verb decides that) or a listed
    # contrast pair such as preterite/imperfect (core/tenses.py). Those pairs
    # have no trigger word, so their questions are dealt a clear-cut cue type
    # (cue_plan below); every other quiz is written freely.
    choose_mode = (
        list_type == "verb" and verb_mode == "choose" and can_choose_tense(target_language, valid_tenses)
    )
    # One tense per pair, decided here (see _assign_tenses). A retry for a
    # single pair passes its tense back in so it keeps the same assignment.
    if list_type == "verb" and valid_tenses:
        assigned_tenses = _assigned_tenses or _assign_tenses(len(pairs), valid_tenses)
    else:
        assigned_tenses = None
    tense_labels = get_tense_labels(target_language, valid_tenses)
    if len(tense_labels) == 1:
        tense_instruction = (
            f'For every VERB pair in this batch (see the Verb conjugation guidance below), conjugate it '
            f'specifically in the {tense_labels[0]} — do not vary the tense for verb pairs in this batch, use '
            f'{tense_labels[0]} for all of them. Still vary the subject/person across questions so they are not all '
            f'identical.'
        )
    elif len(tense_labels) > 1:
        # Each pair is given its own tense (see _assign_tenses) instead of
        # leaving "spread across these" to the model, which defaulted to the
        # most common tenses and left the others untested.
        assignment = "; ".join(
            f"pair {n}: {label}"
            for n, label in enumerate(get_tense_labels(target_language, assigned_tenses), start=1)
        )
        tense_instruction = (
            f'For every VERB pair in this batch (see the Verb conjugation guidance below), conjugate it in the '
            f'tense assigned to it here. The assignment is by position, pair 1 being the first pair in the list: '
            f'{assignment}. Use exactly the assigned tense for each pair; do not swap or substitute. Still vary '
            f'the subject/person across questions so they are not all identical.'
        )
    else:
        tense_instruction = ""

    if list_type == "verb":
        variety_plan = (
            "Sentence plan, by position (pair 1 first). Follow it so the sentences do not all look alike. A "
            "companion verb is a DIFFERENT verb, already conjugated and visible in the sentence, never the "
            "bracketed verb itself; its tense must relate to the blank's tense the way a native speaker would "
            "naturally pair them, so that it, not a guess, tells the learner which tense the blank needs: "
        ) + "; ".join(
            f"pair {n}: {shape}, set in {setting}"
            for n, (shape, setting) in enumerate(_assign_variety(len(pairs)), start=1)
        ) + "."
    else:
        variety_plan = ""

    cue_plan = ""
    if choose_mode and assigned_tenses:
        paired = {t for pair in CONTRAST_PAIRS.get(target_language, []) for t in pair if all(x in valid_tenses for x in pair)}
        used = {}
        parts = []
        for n, tense in enumerate(assigned_tenses, start=1):
            options = CUE_TYPES.get(tense) if tense in paired else None
            if not options:
                continue
            pool = used.setdefault(tense, [])
            if not pool:
                pool.extend(random.sample(options, len(options)))
            parts.append(f"pair {n}: {pool.pop()}")
        if parts:
            cue_plan = (
                "Cue plan for the tense contrast. For the pairs listed here, build the sentence around the "
                "given kind of cue, so that the cue itself makes the assigned tense the only natural choice and "
                "the other selected tenses would sound wrong or change the meaning. Use one or two short "
                "sentences: an earlier sentence can set the scene or supply the cue (the blank may be in "
                "either sentence). Keep the sentence natural, not strained. Do not mention or define the tense. "
                + "; ".join(parts) + "."
            )

    if choose_mode:
        # The learner is NOT told the tense: working out which one the sentence
        # needs is the skill being tested, so the sentence has to carry the
        # signal, and only for the assigned tense. Stated as principles (what
        # kinds of signal exist), never as per-language word lists.
        selected_labels = ", ".join(tense_labels)
        tense_signal_instruction = (
            f"The learner is NOT told which tense or mood to use — working it out from the sentence is the skill "
            f"being tested. So write each sentence so that its assigned tense, and none of the other tenses in "
            f"this quiz ({selected_labels}), is the correct choice. Let the signal come from meaning and grammar "
            f"the way a native speaker would naturally say it: when the action happens, whether it is a single "
            f"completed event, a habit or a background situation, a hypothetical or unlikely condition, or a "
            f"trigger such as a wish, doubt, emotion, request or 'if' clause that requires a particular mood. "
            f"Prefer to let another verb in the sentence, already conjugated, carry the signal (for example a "
            f"background situation that an event happens in, or a verb that requires a particular mood after it). "
            f"Vary both the kind of signal and where it sits. A time expression at the start of the sentence "
            f"is only one option, and no more than about one question in four may begin with one; the others "
            f"can carry the signal mid-sentence or at the end, in a subordinate clause, in a preceding clause "
            f"or a short second sentence that sets the scene, in a question, or in a line of dialogue. Also "
            f"vary the subject and the sentence structure. Never name the tense in the question. If a signal would fit "
            f"more than one tense in this quiz, rewrite the sentence until it fits only the assigned one, and "
            f"avoid subject and verb combinations whose conjugated forms are identical in two of the selected "
            f"tenses."
        )
        fits_instruction = (
            f'7. In the "other_tenses_that_fit" field, list the exact value strings (from this list: '
            f'{json.dumps(valid_tenses)}) of any OTHER selected tense that would also be a correct, natural way '
            f'to complete this exact sentence with this subject and meaning. Be strict: judge the finished '
            f'sentence as a learner would, who does not know the intended tense. Use an empty list when only the '
            f'assigned tense fits.'
        )
    else:
        tense_signal_instruction = (
            "The learner is told which tense the quiz uses, so the sentence does NOT need a time expression "
            "or any other clue to signal it. Write a natural sentence the way a native speaker would: a time "
            "expression is optional, and when you use one it can go anywhere in the sentence, including the "
            "end. No more than about one question in four should begin with a time expression, and the others "
            "should not all open the same way; vary the subject/person and the "
            "sentence structure across the batch. If the tense or mood is only used after a grammatical "
            "trigger (as a subjunctive is), build that trigger naturally into the sentence."
        )
        fits_instruction = ""

    # Which regional variety the sentences are written in (empty if the
    # language has none configured) — see core/varieties.py.
    variety_instruction = get_variety_instruction(target_language)

    # Only for a "Target My Mistakes" quiz: steer the questions toward the
    # skill the learner's last quiz showed them struggling with. Not used in
    # flip mode (that's a separate, comprehension-only prompt).
    focus_instruction = (
        f"""FOCUS FOR THIS QUIZ: this learner is specifically struggling with: {focus}
                Write the questions so that as many as possible require exactly that skill. For verb pairs, choose the
                subject and tense that exercise it (this takes precedence over the earlier instruction to vary the
                subject and tense — but if a specific tense was required above, stay within that tense). For spelling
                or accent problems, choose forms where it matters. Leave a few questions ordinary so the quiz is not a
                monotonous drill. Never mention this focus, or the learner's weakness, in any question text."""
        if focus
        else ""
    )

    # Pairs may carry an "id" (from a saved list, used below to stamp each
    # returned Question with its source vocab_pair_id) that has nothing to
    # do with the question content — strip it before it goes in the prompt.
    prompt_pairs = [{"source word": p["source word"], "target word": p["target word"]} for p in pairs]

    # Flip mode tests comprehension instead of production: the target word is
    # given, visible, in a natural sentence — the learner just translates it
    # back to source_language. This is a deliberately separate, much simpler
    # prompt branch (no blank, no whole-category-ambiguity concerns, no verb
    # conjugation) rather than threading a flag through the production prompt
    # below — flip is vocab-only, not meant to interact with verb handling.
    if flip:
        prompt = f""" {prompt_pairs} is a list of dictionaries and each dictionary is in the form "source term : target term". The source term (the first term) is in
                {source_language} — the language the user already knows. The target term (the second term) is in {target_language} — the language the user is learning.

                Write a batch of {batch_size} questions, one per pair, in the same order. This tests the REVERSE
                of normal vocabulary testing: whether the learner can translate a {target_language} word back into
                {source_language}, given the word itself.

                For each pair, write one natural sentence entirely in {target_language} that uses the target_term
                in context, with the target_term itself wrapped in square brackets — e.g. "El perro corre en el
                [parque]." Do NOT blank it out or hide it; the word must be visible exactly as target_term (a
                minimally-inflected natural form, e.g. pluralized, is fine if the sentence calls for it).

                {cefr_guidance}
                This complexity guidance applies to the sentence surrounding the bracketed word, not to the word
                itself.

                The correct_answer for each question must be exactly source_term, verbatim, in {source_language} —
                this is a direct vocabulary pair with a known translation, so do not invent an alternate
                translation, paraphrase, or add extra words.

                Do not include source_term anywhere in the question_text itself — the sentence must be entirely in
                {target_language}, with only the bracketed target_term as the word being tested.

                {variety_instruction}

                Leave the "tense" field empty/null for every question — it only applies to verb-conjugation
                questions, not this comprehension mode.
            """
    elif list_type == "verb":
        # A Verb list is, by definition, entirely verb pairs — every pair
        # gets conjugated, unconditionally, unlike a Vocab list where a
        # verb-shaped entry is tested as an ordinary word (see the vocab
        # branch below). Kept as its own prompt, not a section bolted onto
        # the vocab one, so it isn't diluted by — or diluting — the
        # category-ambiguity framework that only applies to vocab.
        prompt = f""" {prompt_pairs} is a list of dictionaries and each dictionary is in the form "source term : target term". The source term (the first term) is in
                {source_language} — the language the user already knows. The target term (the second term) is in {target_language} — the language the user is learning.
                Every pair in this list is a verb.

                Write a batch of {batch_size} fill-in-the-blank questions, one per pair, in the same order, testing
                whether the learner can conjugate each verb — not just recall its infinitive. For each pair:

                1. Find the bare infinitive to conjugate: if target_term begins with "to ", strip that "to " to get
                   it (e.g. "to walk" → "walk"); otherwise target_term is already the bare infinitive (e.g.
                   "caminar", a Spanish/French infinitive needs no stripping).
                2. Pick a natural subject (a pronoun, a name, or a noun) and conjugate the infinitive for that
                   subject in {target_language}, in the tense required in step 5 (e.g. "caminar" + "ella" +
                   preterite → "caminó").
                3. Make that specific conjugated form — not the infinitive — both the blank and the correct_answer
                   for this question, marking the blank with "_____". Never use the bare infinitive as the answer;
                   that tests recall, not conjugation, which is the entire point of a verb quiz.
                4. After the sentence, append the bare infinitive in parentheses, e.g. "Mi hermano ___ cinco
                   millas. (caminar)". This parenthetical is required on every single question in this batch, with
                   no exceptions. Do not use source_term anywhere in the question text.
                5. {tense_instruction}
                   {tense_signal_instruction}
                   {variety_plan}
                   {cue_plan}
                6. Report which tense/mood the correct_answer you wrote is ACTUALLY in, in the "tense" field, as
                   the exact value string from this list: {json.dumps(all_tense_values)} — not the display label.
                   Report what the conjugated form really is, even if that isn't the tense required: an honest
                   report matters more than matching the request, because a mismatch gets the question
                   regenerated, while a false report tells the learner the wrong tense. This field must be set on
                   every question.
                {fits_instruction}

                {cefr_guidance}
                This complexity guidance applies to the sentence surrounding the blank, not to which verb is
                being tested — that's fixed by the pair.

                Modal/semi-auxiliary verbs (devoir, pouvoir, vouloir, and their equivalents): the blank and
                correct_answer are ONLY the conjugated form of target_term. Any infinitive complement the
                sentence needs must be a DIFFERENT verb, and no form of target_term may appear anywhere else in
                the sentence.

                CRITICAL: every single question's sentence AND its answer must be entirely in {target_language}.
                Do not write any question in {source_language}. Double-check each question before finalizing.

                {variety_instruction}

                {focus_instruction}
            """
    elif list_type == "grammar":
        # Grammar words are tested by the grammar of the sentence, not by
        # translation, so this is its own prompt rather than a section of the
        # vocab one (whose rules are about one distinguishing detail for a noun).
        # Written as principles per kind of word, not per language.
        prompt = f""" {prompt_pairs} is a list of dictionaries and each dictionary is in the form "source term : target term".
                The target term (the second term) is a grammatical function word or short phrase in {target_language} (a
                pronoun, preposition, conjunction, article or similar) that the learner is practicing using correctly. The
                source term is only a hint about which word or role is meant — a short description of its grammatical role,
                or a translation. Never write the source term, or any part of it, into a question.

                Write a batch of {batch_size} fill-in-the-blank questions, one per pair, in the same order. For each:

                1. Give every question two parts: a first part that sets up the context, then a second part with the blank —
                   two short sentences, or one sentence with an earlier clause. Never put the blank in a lone one-clause
                   sentence with nothing before it.
                2. The context must make the target term the ONLY grammatically correct word for the blank:
                   - pronoun or possessive: the first part names the person or thing it refers to, with its number and gender
                   - conjunction or linking word: the two parts have exactly the relationship this word expresses (cause,
                     contrast, condition, time, ...)
                   - preposition: use a verb, noun or adjective that requires this preposition, or a clear relationship of
                     place, time or direction
                   - article, demonstrative or other determiner: include a noun whose gender and number, and whether it was
                     already mentioned or is near or far, require this exact form
                   - question word: write a short exchange where the answer shows what was asked
                   - negation or indefinite word: set it against a positive statement
                3. Before finalizing, name the two or three words of the same kind that are CLOSEST in meaning or use to
                   the target term (for a preposition, others covering a similar relationship of place, time, direction or
                   cause; for a conjunction, others joining clauses in a similar way), and test each one in the blank. Every
                   one of them must be wrong, or clearly change the meaning, in this sentence. If any still fits, rewrite
                   until none does. Make the exact relationship unmistakable through the nouns and the situation you choose
                   (for example contact versus no contact, inside versus nearby, movement versus rest, a point in time versus
                   a span, a limit versus a start), and avoid vague scenes where several words would sound natural.
                4. If the language normally leaves this kind of word out (for example subject pronouns in a language that
                   drops them), build a contrast so that including it is natural.

                {cefr_guidance}
                This level guidance applies to the vocabulary and grammar of the sentences, with one exception: this kind of
                question needs two parts, so at the lowest levels use two short simple sentences rather than a subordinate
                clause.

                CRITICAL: every question's sentences AND its answer must be entirely in {target_language}, never in
                {source_language}. Use "_____" to mark the blank. The blank and correct_answer are exactly the target term as
                given.

                {variety_instruction}

                {focus_instruction}

                Leave the "tense" field empty/null for every question — it only applies to a Verb list.
            """
    else:
        prompt = f""" {prompt_pairs} is a list of dictionaries and each dictionary is in the form "source term : target term" The source term (the first term) is in the
                {source_language}. This is the language that the user already knows. The target term (the second term) is in the {target_language}. This is the
                language that the user is learning.
                Write a batch of {batch_size} questions. One question per pair, in the same order Each question should be formed with the following guidelines:
                Write a fill in the blanks language quiz type question using a translation of source_term from {source_language}.
                This question is meant to test how well the user knows the target_term. The sentence must include a specific descriptive detail or defining clue about each pair's target term
                so that it is the only word that could logically complete the sentence — not a generic statement
                that many different words could equally complete.

                {cefr_guidance}
                This complexity guidance applies to the sentence surrounding the blank, not to the target_term itself — the target_term is fixed by the pair and must not be simplified or substituted.

                "CRITICAL: every single question's sentence AND its answer must be entirely in {target_language}.
                Do not write any question in {source_language}. Double-check each question before finalizing —
                the sentence language and the answer language must always match {target_language}."
                Here are examples of well-constrained questions:

                Situational/scenario-based (like the math exam one): "Este examen de matemáticas es muy ___, no entiendo nada." → difícil
                Cause-and-effect/reasoning-based: "Como no dormí anoche, hoy me siento muy ___." (Since I didn't sleep last night, today I feel very ___.) → cansado (tired)
                Comparison-based: "A diferencia de mi hermano, que es muy alto, yo soy bastante ___." (Unlike my brother, who is very tall, I am quite ___.) → bajo (short)
                Contrast with another named person (useful for disambiguating within a category, e.g. family roles, without resorting to a definition): "Aunque mi padre cocina muy bien, mi ___ siempre prefiere pedir comida a domicilio." (Even though my father cooks well, my ___ always prefers to order delivery food.) → madre

                Here are some bad exmaples:
                Too generic: "Mi ___ es muy grande." → fails because many nouns fit
                Definitional: "Un edificio residencial independiente con paredes y techo donde vive una sola familia es una ___." → fails
                because it defines the word instead of using it naturally
                Leaks the answer: "Mis padres me compraron un ___ grande y peludo. (perro)" → fails because the parenthetical directly reveals the translation
                Whole-category ambiguity: "Usé el ___ para arreglar la tele." (I used the ___ to fix the TV.) → fails because any tool
                (destornillador, martillo, alicate...) fits equally well, not just the intended one. Same problem with "Me gusta comer ___
                para el almuerzo." (any food fits) or "Mi ___ amable me despierta y me hace el desayuno." (any family member fits).

                Before finalizing each question, check it against this: could an entire CATEGORY of words — not just the exact target term —
                fit the blank equally well (any tool, any food, any family member, any color, etc.)? If swapping in a different member of
                that same category would still make the sentence sound completely natural, the sentence is not specific enough. Fix it with
                a natural, concrete, distinguishing detail — a specific action, cause, contrast with another named person, or fact — that is
                true of the target word but not of other members of its category. Do NOT fix it by turning the sentence into a dictionary-style
                definition (e.g. "the person who gave birth to me") — that trades one banned pattern for another. Natural techniques like
                contrasting with another named person (see the madre/padre example above), pronouns, or situational context work better than
                spelling out what the word means.

                A pair may look like a verb (source_term or target_term begins with "to ", e.g. "to walk"), but this
                is a VOCABULARY list, not a verb-conjugation quiz — treat every pair as an ordinary word regardless
                of its shape. The blank and correct_answer are the target_term exactly as given (its bare infinitive
                form, e.g. "caminar"), never a conjugated form, and no parenthetical infinitive is added. The
                whole-category-ambiguity check above still applies to these pairs like any other.

                CRITICAL: every single question's sentence AND its answer must be entirely in {target_language}.
                Do not write any question in {source_language}. Double-check each question before finalizing.

                {variety_instruction}

                {focus_instruction}

                Now write a similar question for target term
                The question should be a natural sentence phrased to test the user's knowledge of {target_language}
                Do NOT write the question as a dictionary-style definition of target term.
                The sentence should use the word naturally, in a realistic situation or context,
                not describe or define what the word means.
                Use "_____" to mark where the blank goes. The blank is the target_term.
                Do not use source_term in the question text.

                Leave the "tense" field empty/null for every question — it only applies to a Verb list.

            """

    


    if flip:
        question_model = FLIP_QUESTION_MODEL
        thinking_config = None
    else:
        question_model = QUESTION_MODEL
        thinking_config = types.ThinkingConfig(thinking_level=types.ThinkingLevel.LOW)

    try: 
        response = client.models.generate_content(
        model = question_model,
        contents = prompt,
        config = types.GenerateContentConfig(
            response_mime_type= "application/json",
            response_schema= GeneratedBatch,
            thinking_config = thinking_config

        )
    )

    except Exception as e:
        raise GeminiAPIError(f"generate_question_batch failed: {e}") from e


    questions = [_repair_question(Question(**q.model_dump())) for q in response.parsed.questions]
    # The prompt guarantees "one question per pair, in the same order" —
    # zip by position rather than asking Gemini to echo an id back, which
    # would be both unreliable and unnecessary.
    for question, pair in zip(questions, pairs):
        question.vocab_pair_id = pair.get("id")
        question.hint = pair["source word"] if list_type == "grammar" and not flip else None

    # Modal verbs (devoir, pouvoir, ...) occasionally trip the self-collision
    # bug the prompt above warns against; verb pairs occasionally get left
    # unconjugated (answer == the bare infinitive) or lose their trailing
    # "(infinitive)" hint entirely, despite the prompt spelling both out.
    # Retry just the affected pair (up to _retries_left times) rather than
    # regenerating the whole batch — keeps the quiz's word selection intact
    # and only spends extra calls when a question actually needs it.
    if _retries_left > 0:
        for i, question in enumerate(questions):
            pair = pairs[i]
            needs_retry = _answer_duplicated_in_sentence(question) or (
                list_type == "grammar" and _grammar_missing_context(question)
            ) or (
                list_type == "verb"
                and (
                    _verb_answer_is_bare_infinitive(question, pair)
                    or _verb_parenthetical_missing(question)
                    or _verb_tense_mismatch(question, [assigned_tenses[i]] if assigned_tenses else [])
                )
            )
            # A "choose the tense" question where a second selected tense also
            # fits has two right answers. Regenerated once (not the full
            # retry budget): this check is the costly one, and one more try
            # clears most of them.
            ambiguous = (
                choose_mode
                and not needs_retry
                and bool(_other_tenses_that_fit(question, valid_tenses, assigned_tenses[i]))
            )
            if not (needs_retry or ambiguous):
                continue
            try:
                retried = generate_question_batch(
                    [pairs[i]],
                    source_language,
                    target_language,
                    1,
                    level,
                    verb_tenses,
                    flip,
                    focus,
                    list_type,
                    verb_mode,
                    [assigned_tenses[i]] if assigned_tenses else None,
                    _retries_left=0 if ambiguous else _retries_left - 1,
                )
                questions[i] = retried[0]
            except GeminiAPIError:
                pass  # keep the original rather than fail the whole batch

    for question in questions:
        question.other_tenses_that_fit = None  # internal self-check, never sent on
        question.tense_hidden = choose_mode

    return questions


SKIPPED_ANSWER = "(skipped)"


def split_quiz_evidence(attempts: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Sorts one quiz's recorded attempts into (wrong, correct), each item
    {"question", "typed", "correct"}.

    - wrong: graded incorrect. Skipped questions are left out entirely — a
      skip records no typed answer, so it carries no information about
      what kind of mistake is being made.
    - correct: graded correct. Answers accepted only because accents were
      ignored count as correct here too — the quiz accepted them, so the
      feedback doesn't hold them against the learner.
    """
    wrong, correct = [], []
    for attempt in attempts:
        typed = (attempt.get("user_answer") or "").strip()
        expected = (attempt.get("correct_answer") or "").strip()
        item = {"question": attempt.get("question_text") or "", "typed": typed, "correct": expected}
        if not attempt["was_correct"]:
            if typed == SKIPPED_ANSWER:
                continue
            wrong.append(item)
        else:
            correct.append(item)
    return wrong, correct


def analyze_last_quiz(
    wrong: list[dict],
    correct: list[dict],
    all_pairs: list[dict],
    target_language: str,
    count: int,
    message_language: str = "English",
) -> dict:
    """
    Reads ONE quiz's real answers — what was asked, what the learner typed,
    what was expected — and names what their mistakes have in common, as
    specifically as the evidence supports (a broad category when that's all
    the evidence shows, an exact feature like a specific ending or stem
    change when several mistakes share it, and plainly "no clear pattern"
    when they don't). Also picks `count` words from the full list that
    would practice that same pattern, and writes a one-sentence `focus`
    for the question writer.

    Returns {"message", "examples", "focus", "targeted_pair_ids"}.
    "examples" are built here from the numbers the model cites, not quoted
    by the model, so they can't be misremembered.

    The caller is responsible for not calling this on too little evidence
    (see MIN_WRONG_ANSWERS_FOR_INSIGHT in api/main.py).
    """
    evidence = [{"n": i, **item} for i, item in enumerate(wrong)]
    correct_summary = [{"question": c["question"], "answer": c["correct"]} for c in correct[:15]]
    full_list = [
        {"id": p["id"], "source word": p["source_term"], "target word": p["target_term"]}
        for p in all_pairs
    ]

    prompt = f""" A language learner is studying {target_language}. Below is their MOST RECENT quiz, question by question.

                MISTAKES, each with a number "n" (what they typed differs from the correct answer):
                {json.dumps(evidence, ensure_ascii=False)}

                QUESTIONS THEY ANSWERED CORRECTLY:
                {json.dumps(correct_summary, ensure_ascii=False)}

                Their full vocabulary list, to choose practice words from:
                {json.dumps(full_list, ensure_ascii=False)}

                Compare what they typed against the correct answer in each item and work out what the mistakes have
                in common. Be as specific as the evidence supports, and no more:
                - If two or more items share a specific feature — a particular ending, a stem change, a tense or
                  person, an accent on a particular form — name that exact feature (for example "missing the e→ie
                  stem change in tú forms like tienes", or "leaving the accent off -ábamos endings").
                - If they share only a broad category (accents in general, conjugation endings in general, noun
                  gender, spelling), name that broad category.
                - If the items have nothing meaningful in common, say plainly that you see no clear pattern and
                  mention the most notable individual slip. Never invent a pattern to sound helpful.
                Describe what you can SEE ("you wrote X where Y was needed"). Present the underlying cause as likely
                ("it looks like you're dropping...") — never as established fact.

                Return:
                - message: one or two encouraging sentences combining one thing they are doing well (only if the
                  correct answers support it) with what is giving them trouble, ending by noting that the next quiz
                  will target it. Write the message in {message_language} — the language the learner reads the app
                  in — even though they are studying {target_language}. Quote any {target_language} words or
                  endings exactly as they are.
                - evidence_indexes: the "n" numbers of up to 4 items above that best support the pattern you named.
                  Use only numbers that appear above.
                - focus: ONE sentence telling a question writer which skill to exercise, for example
                  "present-tense nosotros forms of -ar and -er verbs, where the -amos/-emos ending is required".
                  Use an empty string if there is no clear pattern.
                - targeted_pair_ids: the ids of {count} pairs from the full vocabulary list that would give the most
                  practice on that same pattern. If there is no clear pattern, pick a reasonable mix.
            """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=PatternAnalysis,
            ),
        )
    except Exception as e:
        raise GeminiAPIError(f"analyze_last_quiz failed: {e}") from e

    analysis = response.parsed
    seen, examples = set(), []
    for n in analysis.evidence_indexes:
        if n in seen or not (0 <= n < len(evidence)):
            continue
        seen.add(n)
        item = evidence[n]
        examples.append(f"{item['typed']} → {item['correct']}")
        if len(examples) == 4:
            break

    return {
        "message": analysis.message,
        "examples": examples,
        "focus": analysis.focus.strip(),
        "targeted_pair_ids": analysis.targeted_pair_ids,
    }
