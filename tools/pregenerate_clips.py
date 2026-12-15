#!/usr/bin/env python3
"""
One-off: make the speaker-button clips for every Essentials word ahead of time,
so nobody waits for them (and none counts against a user's daily allowance).

    python tools/pregenerate_clips.py               # dry run: count what is missing
    python tools/pregenerate_clips.py --run         # generate and save the missing clips
    python tools/pregenerate_clips.py --run --languages Spanish --limit 20

Safe to stop and re-run: a word that already has a clip is skipped.

Uses the SUPABASE_KEY in .env (a secret key, which bypasses row-level security).
The database role behind it must also be granted access to the clip table, once,
in the Supabase SQL editor:

    GRANT SELECT, INSERT, UPDATE ON public.tts_clips TO service_role;

Without that, the script stops with "permission denied for table tts_clips".
Not imported by the API; never deployed.
"""
import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from supabase import create_client  # noqa: E402

from core.sample_list_generator import generate_sample_pairs  # noqa: E402
from core.sample_lists import SAMPLE_CATEGORY_META  # noqa: E402
from core.tts import LANGUAGE_CODES, MAX_TEXT_CHARS, clip_key, normalise_text, synthesize, uses_google, voice_name  # noqa: E402
from data.db import find_tts_clip, store_tts_clip  # noqa: E402


def essentials_words(languages):
    """Every distinct (language, normalised text) the Essentials lists can play."""
    words = {language: set() for language in languages}
    for category in SAMPLE_CATEGORY_META:
        for source in LANGUAGE_CODES:
            for target in LANGUAGE_CODES:
                if source == target:
                    continue
                try:
                    pairs = generate_sample_pairs(category, source, target)
                except Exception:  # noqa: BLE001 - this category has no list for this pair
                    continue
                for pair in pairs:
                    for language, field in ((target, "target word"), (source, "source word")):
                        text = normalise_text(pair.get(field, ""))
                        if language in words and text and len(text) <= MAX_TEXT_CHARS:
                            words[language].add(text)
    return [(language, text) for language in languages for text in sorted(words[language])]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", help="generate and save (default is a dry run)")
    parser.add_argument("--languages", default=",".join(LANGUAGE_CODES))
    parser.add_argument("--limit", type=int, default=0, help="only the first N missing clips (0 = all)")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    languages = [l.strip() for l in args.languages.split(",") if l.strip()]
    url = os.environ["SUPABASE_URL"]
    client = create_client(url, os.environ["SUPABASE_KEY"])
    print(f"Engine: {'Google Cloud' if uses_google() else 'Gemini (GOOGLE_TTS_API_KEY not set)'}")
    for language in languages:
        print(f"  {language}: {voice_name(language)}")

    wanted = essentials_words(languages)
    print(f"{len(wanted)} distinct Essentials words. Checking which already have a clip...")
    try:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            exists = list(pool.map(lambda w: find_tts_clip(client, clip_key(*w)) is not None, wanted))
    except Exception as exc:  # noqa: BLE001
        if "42501" in str(exc):
            sys.exit("Permission denied for table tts_clips. Run the GRANT in this file's docstring, then retry.")
        raise
    missing = [w for w, have in zip(wanted, exists) if not have]
    print(f"{len(missing)} missing, {len(wanted) - len(missing)} already done.")
    if args.limit:
        missing = missing[: args.limit]
    if not args.run:
        chars = sum(len(text) for _, text in missing)
        print(f"Dry run. Would generate {len(missing)} clips, about {chars:,} characters. Add --run to do it.")
        return

    def make(item):
        language, text = item
        try:
            wav, seconds = synthesize(language, text)
        except Exception as exc:  # noqa: BLE001
            return f"synth failed {language} {text!r}: {str(exc)[:80]}"
        if not store_tts_clip(client, language, clip_key(language, text), text, wav, seconds):
            return f"save failed {language} {text!r}"
        return None

    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        problems = [r for r in pool.map(make, missing) if r]
    print(f"Done in {time.perf_counter() - started:.0f}s: {len(missing) - len(problems)} saved, {len(problems)} problems.")
    for line in problems[:20]:
        print("  ", line)


if __name__ == "__main__":
    main()
