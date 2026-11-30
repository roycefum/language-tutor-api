# LangReps API

FastAPI backend for **LangReps**, a mobile app for serious language learners. It writes the quiz questions, serves curated vocabulary and grammar lists, stores lists and quiz history, and analyses a learner's mistakes to give tailored feedback and a follow-up quiz that targets them.

The mobile app lives in a separate repo: [langreps-app](https://github.com/roycefum/langreps-app) (React Native + Expo).

**Live API docs:** <https://web-production-662f9b.up.railway.app/docs>

## Stack

- **FastAPI** + Uvicorn
- **Supabase** (Postgres + Auth) for lists, quiz sessions, attempts and user profiles, with Row Level Security
- **Google Gemini** (`google-genai`) for question generation and quiz analysis
- Deployed on **Railway**; pushing to `main` deploys

## Design decisions

- **Language-agnostic prompts.** Nothing in a prompt or a quality check knows a particular language's grammar or time words. Language-specific material lives in data: tense tables (`core/tenses.py`), regional varieties (`core/varieties.py`, e.g. Spain Spanish), and curated word lists. Supporting a new language means adding data, not rewriting prompts.
- **Questions are checked, not trusted.** Each generated batch goes through mechanical checks, and questions that fail are regenerated. Gemini's occasional corrupted accent escapes are repaired before anything reaches a learner.
- **Curated lists are hand-written, not generated.** Grammar word lists (`core/grammar_lists.py`) are small closed classes written by hand per language, so they are free to serve, instant, and correct by construction. Everyday vocabulary lists are served from static tables too.
- **Free for guests.** `/essentials` reads static tables, so anyone can quiz a curated list without an account, and it costs nothing to serve.
- **Feedback only claims what the evidence supports.** See below.
- **Requests act as the user.** Database calls use the caller's access token, so Row Level Security enforces who can see what.

## Setup

Requires Python 3.13.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the repo root (it is gitignored, so never commit it):

```
SUPABASE_URL=...
SUPABASE_KEY=...
GEMINI_API_KEY=...
```

Run locally:

```bash
uvicorn api.main:app --reload
```

The interactive docs are at `http://127.0.0.1:8000/docs`.

## Database

The Supabase project is shared with an older Streamlit prototype. Schema changes live as SQL files in the repo root and are run by hand in the Supabase SQL editor:

- `add_user_profiles_table.sql`: per-user learning languages (table, RLS policies, and the `GRANT` to `authenticated` that Supabase also requires)
- `add_quiz_attempts_tense_tracking.sql`: developer-facing tense tracking on quiz attempts (tense, and whether the tense hint was used)
- `drop_part_of_speech_column.sql`: optional cleanup of a removed column

## Project layout

```
api/
  main.py                    Route definitions
  schemas.py                 Request models
  deps.py                    Auth and DB-client dependencies
auth/
  supabase_auth.py           Sign up, log in, log out, password reset
core/
  question_generator.py      Quiz question writing + last-quiz analysis
  sample_list_generator.py   Builds Essentials lists for a language pair
  sample_lists.py            Essentials categories and their metadata
  everyday_lists.py          Common words, verbs and food tables
  grammar_lists.py           Hand-written grammar word lists per language
  grammar_glossary.py        Grammar labels rendered in the learner's language
  cefr.py, tenses.py         Level and verb-tense guidance for prompts
  varieties.py               Regional variety per language (e.g. Spain Spanish)
data/
  db.py                      Supabase queries
  models.py                  Pydantic models
tools/
  review_questions.py        Developer-only question review harness
```

## API overview

Auth is a bearer token from `/login`. Public routes: sign-up, log-in, password reset, and `/essentials`.

| Area | Routes |
|---|---|
| Auth | `POST /signup`, `/login`, `/logout`, `/request-password-reset`, `/reset-password`, `/reset-password-with-code`; `DELETE /account` |
| Profile | `GET`/`PATCH /me/profile`; `POST /sample-lists` |
| Essentials | `GET /essentials`, `/essentials/{category}` (no login) |
| Lists | `POST /save-list`; `GET /lists`, `/lists/{id}`; `PATCH`/`PUT`/`DELETE /lists/{id}` |
| Quizzes | `POST /generate-questions`; `GET /lists/{id}/quiz-pairs` |
| Feedback | `GET /lists/{id}/quiz-insight`, `/lists/{id}/quiz-history` |
| Sessions | `POST`/`PATCH /quiz-sessions`; `GET /quiz-sessions`, `/quiz-sessions/completed`, `/quiz-sessions/{id}/attempts`; `DELETE /quiz-sessions/{id}`, `/quiz-sessions/stale/cleanup` |
| Attempts | `POST /quiz-attempts` |

## How the quiz feedback works

- A quiz records each answer: what was asked, what was typed, and the correct answer.
- `GET /lists/{id}/quiz-insight` looks only at the **last completed quiz** on that list. With at least 3 wrong answers, Gemini finds what the mistakes have in common, as specific as the evidence supports and no more, and returns a short message, real "typed → correct" examples, and a `focus` for the next quiz.
- Sending that `focus` to `/generate-questions` writes a quiz that targets the pattern. Ordinary quizzes are a plain random spread with no weighting.
- Answers accepted only because accents were ignored count as correct and are not held against the learner.

## Reviewing question quality

`tools/review_questions.py` generates a batch of questions from a fixed word set and writes a review page, so a prompt or model change can be judged by reading questions rather than by taking quizzes. Every run is saved, and the page can switch between runs to compare them on identical words. Each question also carries automatic, language-independent flags marking where to look first.

```bash
python tools/review_questions.py --tenses all --count 100 --label baseline
```

This tool is not imported by the API and is never deployed.

## Deployment

Pushing to `main` deploys to Railway. Set the three environment variables above in the Railway service settings.
