"""
Text-to-speech for single words and short phrases (the app's speaker button).

Gemini speaks the text it is given, so we send the bare word and name the
language with language_code: any spoken-style instruction in the text ("read
aloud in ...") gets spoken too (measured: 5-6 s and ~140 tokens for one word,
against 0.4-0.9 s and 5-20 tokens for the bare word). Gemini also appends a
162 ms burst of loud static after every clip, which trim_gemini_tail() removes.

Clips are shared by all users and cached by (language, voice, normalised text),
so a word is generated once and every later play is a file download.
"""
import array
import hashlib
import io
import re
import unicodedata
import wave

from google import genai
from google.genai import types

from core.exceptions import GeminiAPIError

TTS_MODEL = "gemini-3.8-flash-lite-tts"
TTS_VOICE = "Kore"

# Target-language codes. English is American on purpose (the app's English
# speakers are American); Spanish is Spain, Portuguese is Portugal.
LANGUAGE_CODES = {"English": "en-US", "Spanish": "es-ES", "French": "fr-FR", "Portuguese": "pt-PT"}

MAX_TEXT_CHARS = 40

# Gemini's limit for these models on our tier is 100 requests/day and 10/minute,
# and failed or retried calls count.
DAILY_REQUEST_LIMIT = 100
PER_USER_DAILY_LIMIT = 25

SAMPLE_RATE = 24000


class TTSQuotaError(GeminiAPIError):
    """Gemini answered 429 (its own per-minute or per-day quota), so the clip can't be made right now."""


def normalise_text(text):
    """
    Trim, collapse runs of whitespace, Unicode NFC and lowercase, keeping
    accents (pão and pao are different words and must not share a clip).
    Returns "" for empty input.
    """
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text or "")).strip().lower()


def clip_key(language, text):
    """Cache key for a clip: a hash of (language, voice, normalised text)."""
    raw = f"{language}|{TTS_VOICE}|{normalise_text(text)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def trim_gemini_tail(pcm):
    """
    Drop the burst of loud static Gemini TTS appends after the speech (measured:
    162 ms on every clip, about 8x louder than the word, with a gap in the
    middle, ending mid-wave). Walk back from the end past 5 ms blocks that are
    very loud or exactly silent; the word itself has already faded to near
    silence before the burst starts. Then fade the last 10 ms so the cut cannot
    click. Returns (pcm, trimmed_ms); trimmed_ms is 0 when no burst was found.
    """
    samples = array.array("h")
    samples.frombytes(pcm)
    block = 120  # 5 ms at 24 kHz
    blocks = len(samples) // block
    rms = [(sum(x * x for x in samples[i * block:(i + 1) * block]) / block) ** 0.5 for i in range(blocks)]
    keep = blocks
    while keep > 0 and (rms[keep - 1] > 8000 or rms[keep - 1] == 0):
        keep -= 1
    cut = keep * block
    if cut == 0 or cut == len(samples):
        return pcm, 0
    trimmed = samples[:cut]
    fade = 240  # 10 ms
    for i in range(fade):
        trimmed[cut - fade + i] = int(trimmed[cut - fade + i] * (1 - (i + 1) / fade))
    return trimmed.tobytes(), round((len(samples) - cut) / (SAMPLE_RATE / 1000))


def wav_bytes(pcm):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm)
    return buffer.getvalue()


_client = None


def _gemini_client():
    global _client
    if _client is None:
        _client = genai.Client()  # reads GEMINI_API_KEY
    return _client


def synthesize(language, text):
    """
    One Gemini TTS call for already-normalised text. Returns (wav bytes, seconds).
    Raises TTSQuotaError on Gemini's 429 and GeminiAPIError on any other failure.
    """
    if language not in LANGUAGE_CODES:
        raise ValueError(f"No voice for language: {language}")
    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            language_code=LANGUAGE_CODES[language],
            voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=TTS_VOICE)),
        ),
    )
    try:
        response = _gemini_client().models.generate_content(model=TTS_MODEL, contents=text, config=config)
        pcm = response.candidates[0].content.parts[0].inline_data.data
    except Exception as exc:  # noqa: BLE001
        if "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):
            raise TTSQuotaError(str(exc)[:200]) from exc
        raise GeminiAPIError(str(exc)[:200]) from exc
    pcm, _ = trim_gemini_tail(pcm)
    return wav_bytes(pcm), len(pcm) / (SAMPLE_RATE * 2)
