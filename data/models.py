from pydantic import BaseModel
from typing import List, Optional



class Question(BaseModel):
    question_text: str
    correct_answer: str
    skill_category: str
    # Which vocab pair this question was generated from, so an attempt at
    # answering it can be tracked back to a specific word. Stamped by
    # generate_question_batch() after Gemini returns — not something Gemini
    # is asked to produce itself. None for pairs with no id (ad-hoc/unsaved
    # lists, which have no attempt history to track anyway).
    vocab_pair_id: Optional[str] = None
    # Which tense/mood value (e.g. "preterite" — matching core/tenses.py's
    # TENSES_BY_LANGUAGE value strings, not its display label) THIS
    # question actually conjugates in. Unlike vocab_pair_id, this one IS
    # asked of Gemini directly — in multi-tense mode it picks the tense
    # per question itself, so there's no other way to know afterward which
    # one it landed on. None for vocab questions and flip-mode questions,
    # where tense doesn't apply, and for anything generated before this
    # field existed.
    tense: Optional[str] = None
    # "Choose the tense" verb quizzes only: True when the learner is NOT told
    # the tense up front, so the quiz screen hides the label until after the
    # answer. Stamped by generate_question_batch(), never written by Gemini;
    # stored with the question, so a resumed quiz behaves the same way.
    tense_hidden: bool = False
    # "Choose the tense" quizzes only, Gemini's self-check: any OTHER selected
    # tenses that would also be a correct, natural answer to this exact
    # sentence. A non-empty list means the question is ambiguous and gets
    # regenerated; cleared before the question is returned.
    other_tenses_that_fit: Optional[List[str]] = None
    # The pair's label ("subject pronoun, I, 1st person, singular"), shown above
    # a grammar question so the learner knows which form is wanted. Stamped by
    # generate_question_batch() from the pair, never written by Gemini; None
    # for every other list type and for flip questions.
    hint: Optional[str] = None

# What Gemini is actually asked to write, as its response schema. A smaller
# schema than Question on purpose: the model is billed for every token it
# outputs, and fields that code stamps afterwards (vocab_pair_id, hint,
# tense_hidden) would otherwise be written out as null/false in every single
# question. generate_question_batch() turns each of these into a Question.
class GeneratedQuestion(BaseModel):
    question_text: str
    correct_answer: str
    skill_category: str
    tense: Optional[str] = None
    other_tenses_that_fit: Optional[List[str]] = None


class GeneratedBatch(BaseModel):
    questions: List[GeneratedQuestion]


class QuestionBatch(BaseModel):
    questions: List[Question]



class VocabListMeta(BaseModel):
    """
    The metadata cluster that used to travel as 4-5 separate positional
    parameters through create_list/update_list/save_list and the
    /save-list API schema — name, source, and the language pair are what
    identifies a list; list_type is stored alongside them. Bundling them
    here means a function taking a VocabListMeta can't have its fields
    passed in the wrong order, and model_dump() hands back exactly the
    dict these functions already needed to build for an insert/update.
    """
    name: str
    source: str
    source_language: str
    target_language: str
    list_type: str = "vocab"


class PatternAnalysis(BaseModel):
    # One or two encouraging, specific sentences naming what the learner is
    # doing well and what pattern is giving them trouble — shown directly
    # to the user on Generate Quiz / Quiz Complete.
    message: str
    # Numbers ("n") of the mistakes the analyzer was shown that
    # best support the pattern it named. The server turns these into
    # "typed -> correct" examples itself rather than trusting the model to
    # quote answers back accurately.
    evidence_indexes: List[int]
    # One sentence telling the question writer which skill to exercise
    # (e.g. "present-tense nosotros forms of -ar verbs"). Empty string when
    # there's no clear pattern.
    focus: str
    # Pair ids (from the full list) that would give the most practice on
    # that pattern — used to pick the words for the targeted quiz.
    targeted_pair_ids: List[str]
