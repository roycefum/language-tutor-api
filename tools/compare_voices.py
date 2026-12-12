#!/usr/bin/env python3
"""
Developer-only tool: generate the SAME short words in several text-to-speech
voices and put them on one page, so voices can be judged by ear side by side
before one is chosen for the app. Not imported by the API; never deployed.

    python tools/compare_voices.py --languages Spanish,French,Portuguese
    python tools/compare_voices.py --languages Portuguese --limit 8 --label pt-check
    python tools/compare_voices.py --list-gemini-models

Providers (Stage 1):
  gemini  uses the GEMINI_API_KEY already in .env. No new account.
  google  Google Cloud Text-to-Speech. Only runs when GOOGLE_TTS_API_KEY is set
          in .env (a Google Cloud API key with the Text-to-Speech API enabled);
          otherwise it is skipped and the page simply has no Google columns.

Each run is saved in tools/voice_reports/<run id>/ with the clips and an
index.html. Open the page, press play, and (optionally) tick "Blind" to hide
which voice is which until you reveal them.

The word lists are on purpose the hard cases: accents, nasal and elided forms,
and one-letter words, which is where text-to-speech most often fails. A clip
that is much longer than a single word needs is flagged, since a model-based
voice sometimes reads its own instruction aloud or adds extra sounds.

Cost: a few hundred short clips; Gemini's real token usage is recorded per
clip and totalled, so the cost estimate is measured rather than guessed.
"""
import argparse
import base64
import datetime
import hashlib
import html
import json
import os
import pathlib
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from core.tts import trim_gemini_tail  # noqa: E402
from core.varieties import VARIETY_BY_LANGUAGE  # noqa: E402

REPORTS = ROOT / "tools" / "voice_reports"

# Words chosen to expose weak voices, not easy ones. Single letters and short
# function words are included on purpose: they are where voices fail most.
WORDS = {
    "Spanish": ["coche", "ordenador", "llave", "jamón", "zumo", "ñandú", "queso", "calle",
                "pero", "él", "a", "o", "y", "cuyo", "vosotros", "ciudad", "hacia", "físico",
                "desayuno", "aquello"],
    "French": ["l'ami", "à côté de", "œuf", "oignon", "ville", "huile", "grenouille", "tu",
               "à", "où", "est", "quatre", "heureux", "j'ai", "chez", "nourriture", "pays",
               "bœuf", "parce que", "lequel"],
    "Portuguese": ["pão", "mãe", "ananás", "connosco", "coração", "nós", "lhe", "o", "a", "à",
                   "e", "pequeno-almoço", "gelado", "bolacha", "ontem", "também", "daquele",
                   "pelos", "porquê", "cujo"],
    "English": ["water", "thought", "through", "world", "the", "a", "I", "colonel", "fruit",
                "comfortable", "women", "though", "island", "queue", "whose", "schedule"],
}

GOOGLE_LANGUAGE_CODES = {"Spanish": "es-ES", "French": "fr-FR", "Portuguese": "pt-PT", "English": "en-US"}

# Gemini TTS rates in USD per 1M audio output tokens, from Google's pricing page:
# (through 2026-12-31, from 2027-01-01).
GEMINI_AUDIO_RATES = {
    "gemini-3.8-flash-tts": (9.0, 18.0),
    "gemini-3.8-flash-lite-tts": (6.0, 12.0),
}

MAX_NORMAL_SECONDS = 3.5  # longer than this for one short word is suspicious


def slug(text):
    clean = re.sub(r"[^\w]+", "-", text, flags=re.UNICODE).strip("-").lower() or "x"
    return f"{clean[:24]}-{hashlib.md5(text.encode()).hexdigest()[:6]}"


# --------------------------------------------------------------------------- Gemini

def gemini_client():
    from google import genai
    return genai.Client()


def list_gemini_models():
    client = gemini_client()
    for model in client.models.list():
        if "tts" in model.name.lower():
            print(model.name)


def gemini_clip(client, model, voice, language, word, out_path):
    """One clip. Returns (seconds, output_tokens)."""
    from google.genai import types

    # Send the bare word and name the language with language_code. Any spoken-style instruction in
    # the text ("read aloud in ...") gets spoken too: measured 5-6 s and ~140 tokens for one word,
    # against 0.4-0.8 s and 5-16 tokens for the bare word.
    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            language_code=GOOGLE_LANGUAGE_CODES[language],
            voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)),
        ),
    )
    for attempt in range(5):  # free-tier quota (429) comes in bursts; back off and retry
        try:
            response = client.models.generate_content(model=model, contents=word, config=config)
            break
        except Exception as error:
            if "429" not in str(error) or attempt == 4:
                raise
            time.sleep(8 * (attempt + 1))
    pcm = response.candidates[0].content.parts[0].inline_data.data
    pcm, _ = trim_gemini_tail(pcm)
    # Gemini TTS returns raw 16-bit mono PCM at 24 kHz; wrap it so browsers can play it.
    with wave.open(str(out_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(24000)
        wav.writeframes(pcm)
    seconds = len(pcm) / (24000 * 2)
    tokens = getattr(response.usage_metadata, "candidates_token_count", None) or 0
    return seconds, tokens


# --------------------------------------------------------------------------- Google Cloud

def google_request(path, key, payload=None):
    url = f"https://texttospeech.googleapis.com/v1/{path}{'&' if '?' in path else '?'}key={key}"
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())


def google_pick_voices(key, language, per_family=1):
    """Up to per_family voice(s) from each high-quality family for the language."""
    code = GOOGLE_LANGUAGE_CODES[language]
    voices = google_request(f"voices?languageCode={code}", key).get("voices", [])
    picked = []
    for family in ("Chirp3-HD", "Neural2", "Wavenet"):
        names = sorted(v["name"] for v in voices if family in v["name"])
        picked.extend(names[:per_family])
    return picked


def google_clip(key, language, voice, word, out_path):
    """One clip. Returns (seconds or None, 0). MP3 length is estimated from size."""
    payload = {
        "input": {"text": word},
        "voice": {"languageCode": GOOGLE_LANGUAGE_CODES[language], "name": voice},
        "audioConfig": {"audioEncoding": "MP3"},
    }
    result = google_request("text:synthesize", key, payload)
    audio = base64.b64decode(result["audioContent"])
    out_path.write_bytes(audio)
    return None, 0


# --------------------------------------------------------------------------- run

def with_retries(fn, attempts=3):
    for attempt in range(attempts):
        try:
            return fn()
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 503) or attempt == attempts - 1:
                raise
        except Exception:  # noqa: BLE001 - a flaky call should not stop the whole run
            if attempt == attempts - 1:
                raise
        time.sleep(2 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--languages", default="Spanish,French,Portuguese")
    parser.add_argument("--providers", default="gemini,google")
    parser.add_argument("--gemini-models", default="gemini-3.8-flash-tts,gemini-3.8-flash-lite-tts")
    parser.add_argument("--gemini-voices", default="Kore,Puck")
    parser.add_argument("--limit", type=int, default=0, help="only the first N words per language (0 = all)")
    parser.add_argument("--label", default="comparison")
    parser.add_argument("--list-gemini-models", action="store_true")
    args = parser.parse_args()

    if args.list_gemini_models:
        list_gemini_models()
        return

    languages = [l.strip() for l in args.languages.split(",") if l.strip()]
    providers = [p.strip() for p in args.providers.split(",") if p.strip()]
    google_key = os.environ.get("GOOGLE_TTS_API_KEY")
    if "google" in providers and not google_key:
        print("GOOGLE_TTS_API_KEY not set in .env: skipping the Google Cloud column(s).")
        providers.remove("google")

    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + "_" + re.sub(r"[^\w-]+", "-", args.label)
    run_dir = REPORTS / run_id
    (run_dir / "clips").mkdir(parents=True)

    # voices[language] = list of dicts: {key, label, provider, voice, model}
    voices = {}
    gemini = None
    for language in languages:
        voices[language] = []
        if "gemini" in providers:
            for model in args.gemini_models.split(","):
                for voice in args.gemini_voices.split(","):
                    voices[language].append({
                        "key": f"gemini-{model.strip()}-{voice.strip()}", "provider": "gemini",
                        "label": f"Gemini {model.strip().replace('gemini-', '')} / {voice.strip()}",
                        "voice": voice.strip(), "model": model.strip(),
                    })
        if "google" in providers:
            for name in google_pick_voices(google_key, language):
                voices[language].append({"key": f"google-{name}", "provider": "google",
                                         "label": f"Google {name}", "voice": name, "model": None})
    if "gemini" in providers:
        gemini = gemini_client()

    jobs = []
    for language in languages:
        words = WORDS[language][: args.limit or None]
        for voice in voices[language]:
            folder = run_dir / "clips" / language
            folder.mkdir(parents=True, exist_ok=True)
            for word in words:
                ext = "wav" if voice["provider"] == "gemini" else "mp3"
                jobs.append((language, voice, word, folder / f"{voice['key']}__{slug(word)}.{ext}"))

    print(f"Generating {len(jobs)} clips ...")
    results = {}

    def run(job):
        language, voice, word, path = job
        try:
            if voice["provider"] == "gemini":
                seconds, tokens = with_retries(lambda: gemini_clip(gemini, voice["model"], voice["voice"], language, word, path))
            else:
                seconds, tokens = with_retries(lambda: google_clip(google_key, language, voice["voice"], word, path))
            results[(language, voice["key"], word)] = {"file": str(path.relative_to(run_dir)), "seconds": seconds, "tokens": tokens}
        except Exception as exc:  # noqa: BLE001
            results[(language, voice["key"], word)] = {"error": str(exc)[:200]}

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run, jobs))

    # Measured Gemini cost for this run, at both rate periods.
    spend = {}
    for (language, key, word), r in results.items():
        if r.get("tokens"):
            model = next(v["model"] for v in voices[language] if v["key"] == key)
            spend.setdefault(model, [0, 0])
            spend[model][0] += r["tokens"]
            spend[model][1] += 1
    cost_lines = []
    for model, (tokens, clips) in spend.items():
        now_rate, later_rate = GEMINI_AUDIO_RATES.get(model, (0, 0))
        per_clip = tokens / clips
        cost_lines.append(
            f"{model}: {clips} clips, {tokens} audio tokens ({per_clip:.0f}/clip); "
            f"this run ${tokens * now_rate / 1e6:.4f}; per word ${per_clip * now_rate / 1e6:.5f} "
            f"now, ${per_clip * later_rate / 1e6:.5f} from 2027-01-01"
        )

    (run_dir / "results.json").write_text(json.dumps(
        {"label": args.label, "voices": voices, "cost": cost_lines,
         "results": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in results.items()}}, ensure_ascii=False, indent=1))
    (run_dir / "index.html").write_text(build_html(args.label, languages, voices, results, cost_lines), encoding="utf-8")

    errors = sum(1 for r in results.values() if "error" in r)
    print("\n".join(cost_lines))
    print(f"{len(results) - errors} clips ok, {errors} errors")
    print(f"Open: {run_dir / 'index.html'}")


def build_html(label, languages, voices, results, cost_lines):
    esc = html.escape
    sections = []
    reveal_map = {}
    for language in languages:
        cols = voices[language]
        order = list(range(len(cols)))
        random.Random(language).shuffle(order)  # fixed shuffle per language for blind mode
        blind_letter = {cols[i]["key"]: chr(65 + n) for n, i in enumerate(order)}
        reveal_map.update(blind_letter)
        head = "".join(
            f'<th><span class="real">{esc(c["label"])}</span><span class="blind">Voice {blind_letter[c["key"]]}</span></th>'
            for c in cols)
        rows = []
        for word in WORDS[language]:
            cells = []
            for c in cols:
                r = results.get((language, c["key"], word))
                if r is None:
                    cells.append("<td></td>")
                elif "error" in r:
                    cells.append(f'<td class="err">{esc(r["error"])}</td>')
                else:
                    flag = ""
                    if r["seconds"] and r["seconds"] > MAX_NORMAL_SECONDS:
                        flag = f' <span class="flag">long: {r["seconds"]:.1f}s</span>'
                    dur = f" {r['seconds']:.1f}s" if r["seconds"] else ""
                    cells.append(
                        f'<td><audio controls preload="none" src="{urllib.parse.quote(r["file"])}"></audio>'
                        f'<small>{dur}{flag}</small></td>')
            rows.append(f"<tr><th class='word'>{esc(word)}</th>{''.join(cells)}</tr>")
        sections.append(
            f"<h2>{esc(language)} <small>({esc(VARIETY_BY_LANGUAGE.get(language, ''))})</small></h2>"
            f"<div class='scroll'><table><thead><tr><th></th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>")
    costs = "".join(f"<li>{esc(line)}</li>" for line in cost_lines) or "<li>No Gemini usage recorded.</li>"
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Voice comparison: {esc(label)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{{font-family:system-ui,sans-serif;margin:24px;background:#F5EFD5;color:#2E2718}}
table{{border-collapse:collapse}} th,td{{border:1px solid #9C8F6E;padding:6px 8px;vertical-align:top;text-align:left}}
th.word{{font-weight:700;white-space:nowrap}} audio{{width:210px;height:34px}}
small{{display:block;opacity:.7}} .flag{{color:#c0392b;font-weight:700}} .err{{color:#c0392b;font-size:12px;max-width:210px}}
.scroll{{overflow-x:auto}} .blind{{display:none}} body.blind .blind{{display:inline}} body.blind .real{{display:none}}
label{{font-weight:700}} ul{{margin:8px 0 20px}}
</style></head><body>
<h1>Voice comparison: {esc(label)}</h1>
<p><label><input type="checkbox" id="blind"> Blind: hide which voice is which</label></p>
<h3>Measured Gemini cost</h3><ul>{costs}</ul>
<p>Flag "long" = much longer than one word needs; the voice may have added extra sounds or read its instruction aloud.</p>
{''.join(sections)}
<script>
document.getElementById('blind').addEventListener('change', e => document.body.classList.toggle('blind', e.target.checked));
document.addEventListener('play', e => {{ document.querySelectorAll('audio').forEach(a => {{ if (a !== e.target) a.pause(); }}); }}, true);
</script></body></html>"""


if __name__ == "__main__":
    main()
