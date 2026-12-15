"""
Text-to-speech for single words and short phrases (the app's speaker button).

Gemini speaks the text it is given, so we send the bare word and name the
language with language_code: any spoken-style instruction in the text ("read
aloud in ...") gets spoken too (measured: 5-6 s and ~140 tokens for one word,
against 0.4-0.9 s and 5-20 tokens for the bare word). Gemini also appends a
162 ms burst of loud static after every clip, which trim_gemini_tail() removes.

Clips are shared by all users and cached by (language, voice, normalised text),
so a word is generated once and every later play is a file download.

Two engines, chosen by whether GOOGLE_TTS_API_KEY is set:
- Google Cloud Text-to-Speech Wavenet voices (GOOGLE_VOICES). No daily request
  cap and per-minute limits far above what the app needs, which is why it is the
  default when the key is present. Chosen by ear over the other Google voices;
  the Gemini voice sounded best but is capped at 100 new words a day and
  10 a minute (AI Studio rate limits, Tier 1).
- Gemini speech (TTS_MODEL, voice TTS_VOICE), used when there is no Google key.
Each engine's voice is part of the cache key (voice_name), so clips from one
voice are never served as another's.
"""
import array
import base64
import hashlib
import io
import json
import os
import re
import unicodedata
import urllib.error
import urllib.request
import wave

from dotenv import load_dotenv

from google import genai
from google.genai import types

from core.exceptions import GeminiAPIError

load_dotenv()

TTS_MODEL = "gemini-3.8-flash-lite-tts"
TTS_VOICE = "Kore"

# Target-language codes. English is American on purpose (the app's English
# speakers are American); Spanish is Spain, Portuguese is Portugal.
LANGUAGE_CODES = {"English": "en-US", "Spanish": "es-ES", "French": "fr-FR", "Portuguese": "pt-PT"}

MAX_TEXT_CHARS = 40

# Our own caps on new clips per day, to stop runaway use. With Google voices the
# provider has no daily cap, so these only guard cost (about 12 characters a word).
# They were 100 and 25 to match Gemini's limit (100 requests/day, 10/minute on our
# tier; failed or retried calls count).
DAILY_REQUEST_LIMIT = 5000
PER_USER_DAILY_LIMIT = 150

# Google Cloud Text-to-Speech Wavenet voice per language: (language code, voice).
# Spanish, French and Portuguese were picked by ear (quick listening test, 2026-12-15);
# English was not heard. Portuguese is Portugal's voice; the owner said Brazilian is
# also fine for audio (lowest priority).
GOOGLE_VOICES = {
    "English": ("en-US", "en-US-Wavenet-F"),
    "Spanish": ("es-ES", "es-ES-Wavenet-E"),
    "French": ("fr-FR", "fr-FR-Wavenet-F"),
    "Portuguese": ("pt-PT", "pt-PT-Wavenet-E"),
}
GOOGLE_SYNTHESIZE_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"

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


def uses_google():
    """True when clips are made with Google Cloud voices (the key is set), else Gemini."""
    return bool(os.environ.get("GOOGLE_TTS_API_KEY"))


def voice_name(language):
    """The voice that makes this language's clips, part of the cache key."""
    if uses_google() and language in GOOGLE_VOICES:
        return GOOGLE_VOICES[language][1]
    return TTS_VOICE


def clip_key(language, text):
    """Cache key for a clip: a hash of (language, voice, normalised text)."""
    raw = f"{language}|{voice_name(language)}|{normalise_text(text)}"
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
    One text-to-speech call for already-normalised text, on Google Cloud when
    GOOGLE_TTS_API_KEY is set, else Gemini. Returns (wav bytes, seconds).
    Raises TTSQuotaError on a provider 429 and GeminiAPIError on any other failure.
    """
    if language not in LANGUAGE_CODES:
        raise ValueError(f"No voice for language: {language}")
    if uses_google():
        return _synthesize_google(language, text)
    return _synthesize_gemini(language, text)


def _synthesize_google(language, text):
    """One Google Cloud TTS call asking for WAV (LINEAR16 at SAMPLE_RATE), so nothing downstream changes."""
    code, voice = GOOGLE_VOICES[language]
    payload = {
        "input": {"text": text},
        "voice": {"languageCode": code, "name": voice},
        "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SAMPLE_RATE},
    }
    # The key goes in a header, not the URL, so it can't end up in an error message or log.
    request = urllib.request.Request(
        GOOGLE_SYNTHESIZE_URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "X-Goog-Api-Key": os.environ["GOOGLE_TTS_API_KEY"]},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            wav = base64.b64decode(json.loads(response.read())["audioContent"])
        with wave.open(io.BytesIO(wav)) as clip:
            seconds = clip.getnframes() / clip.getframerate()
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise TTSQuotaError(f"Google TTS HTTP 429") from exc
        raise GeminiAPIError(f"Google TTS HTTP {exc.code}") from exc
    except Exception as exc:  # noqa: BLE001
        raise GeminiAPIError(f"Google TTS failed: {str(exc)[:200]}") from exc
    return wav, seconds


def _synthesize_gemini(language, text):
    """One Gemini TTS call. The WAV is trimmed of Gemini's trailing static burst."""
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
