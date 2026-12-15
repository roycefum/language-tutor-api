from collections import OrderedDict

from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.exceptions import GeminiAPIError
from core.varieties import get_variety_instruction

load_dotenv()
client = genai.Client()

# A single word or short phrase in, the same out: the cheapest model is plenty.
TRANSLATE_MODEL = "gemini-3.5-flash-lite"

MAX_WORD_LENGTH = 60

# Words repeat across users (and across a user's retries), so remember recent
# answers in memory: a repeat skips the model call entirely.
_CACHE_SIZE = 2000
_cache: "OrderedDict[tuple, str]" = OrderedDict()


def translate_word(word: str, from_language: str, to_language: str) -> str:
    """
    One suggested translation for the word-entry boxes: just the translated
    word or phrase, no explanation. The prompt is the same for every language;
    which regional variety to write in comes from core/varieties.py.
    """
    key = (from_language, to_language, word.casefold())
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    variety = get_variety_instruction(to_language)
    prompt = (
        f"Translate this {from_language} word or short phrase into {to_language}: {word}\n"
        f"Give the single most common, natural translation, in the same form (a noun stays a noun, an infinitive "
        f"stays an infinitive, include the article if the word is a noun in a language that uses one).\n"
        f"{variety}\n"
        f"Reply with only the translation: no quotes, no explanation, no alternatives, no punctuation added."
    )
    try:
        response = client.models.generate_content(
            model=TRANSLATE_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(max_output_tokens=40, temperature=0),
        )
    except Exception as e:
        raise GeminiAPIError(f"translate_word failed: {e}") from e
    lines = (response.text or "").strip().splitlines()
    result = lines[0].strip().strip("\"'“”«»").strip() if lines else ""
    if result:
        _cache[key] = result
        if len(_cache) > _CACHE_SIZE:
            _cache.popitem(last=False)
    return result
