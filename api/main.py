import time

from fastapi import FastAPI, Request, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials
from core.question_generator import generate_question_batch, analyze_last_quiz, split_quiz_evidence
from core.sample_lists import SAMPLE_CATEGORY_META, STARTER_CATEGORIES, category_name, essentials_for
from core.sample_list_generator import generate_sample_pairs
from core.word_translator import translate_word, MAX_WORD_LENGTH
from api.rate_limit import RateLimiter
from core.exceptions import GeminiAPIError, AuthError, TTSLimitError
from core.tts import TTSQuotaError, LANGUAGE_CODES, clip_key, normalise_text
from data.models import VocabListMeta
from api.schemas import (
    GenerateQuestionsRequest,
    SaveListRequest,
    SignUpRequest,
    LoginRequest,
    LogoutRequest,
    CreateQuizSessionRequest,
    UpdateQuizSessionRequest,
    CreateAttemptRequest,
    RenameListRequest,
    UpdateListPairsRequest,
    RequestPasswordResetRequest,
    ResetPasswordRequest,
    ResetPasswordWithCodeRequest,
    UpdateProfileRequest,
    GenerateSampleListRequest,
    SpeakRequest,
    TranslateWordRequest,
)
from core.helpers import save_list_if_valid
from auth.supabase_auth import (
    sign_up,
    sign_in,
    sign_out,
    delete_own_account,
    request_password_reset,
    reset_password,
    reset_password_with_code,
)
from api.deps import get_current_user_id, get_current_user_id_cached, get_db_client, bearer_scheme
from data.db import (
    create_quiz_session,
    update_quiz_session,
    get_active_sessions,
    get_completed_sessions,
    delete_quiz_session,
    delete_stale_completed_sessions,
    get_quiz_history_for_list,
    get_user_lists,
    get_list_with_pairs,
    delete_list_and_pairs,
    rename_list,
    update_list_pairs,
    delete_all_user_data,
    create_quiz_attempt,
    get_attempts_for_session,
    select_quiz_pairs_for_list,
    get_last_quiz_evidence,
    get_user_profile,
    upsert_user_profile,
    generate_and_save_sample_lists,
    generate_and_save_sample_list,
    get_anon_client,
    find_tts_clip,
    tts_clip_url,
    get_or_create_tts_clip,
)


app = FastAPI()

# Permissive pre-launch: no real users yet, and the Expo app has no fixed
# origin during development (simulator, physical device, Expo Go all differ).
# Tighten to specific origins before this is client-facing.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# EXCEPTION HANDLERS
# ============================================================

@app.exception_handler(GeminiAPIError)
def handle_gemini_api_error(request: Request, exc: GeminiAPIError):
    return JSONResponse(
        status_code=502,
        content={"detail": f"Gemini API request failed: {exc}"},
    )


@app.exception_handler(AuthError)
def handle_auth_error(request: Request, exc: AuthError):
    return JSONResponse(
        status_code=401,
        content={"detail": str(exc)},
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/")
def read_root():
    return {"status": "API is running"}


# ============================================================
# AUTH
# ============================================================

@app.post("/signup")
def route_signup(request: SignUpRequest):
    response = sign_up(request.email, request.password)
    return {
        "user_id": response.user.id if response.user else None,
        "email": response.user.email if response.user else None,
        # Supabase requires email confirmation by default before a session is issued.
        "confirmation_required": response.session is None,
    }


@app.post("/login")
def route_login(request: LoginRequest):
    response = sign_in(request.email, request.password)
    return {
        "access_token": response.session.access_token,
        "refresh_token": response.session.refresh_token,
        "user_id": response.user.id,
        "email": response.user.email,
    }


@app.post("/logout")
def route_logout(request: LogoutRequest, credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    sign_out(credentials.credentials, request.refresh_token)
    return {"status": "logged out"}


@app.post("/request-password-reset")
def route_request_password_reset(request: RequestPasswordResetRequest):
    # Deep link into the app's own reset-password screen (see
    # app/reset-password.tsx) — must be allow-listed as a Redirect URL in
    # the Supabase dashboard's Auth settings, or Supabase silently drops it.
    request_password_reset(request.email, "langrepsapp://reset-password")
    # Always the same response regardless of whether the email exists —
    # matches Supabase's own behavior of not revealing that.
    return {"status": "if that email exists, a reset link was sent"}


@app.post("/reset-password")
def route_reset_password(request: ResetPasswordRequest):
    reset_password(request.access_token, request.refresh_token, request.new_password)
    return {"status": "password updated"}


@app.post("/reset-password-with-code")
def route_reset_password_with_code(request: ResetPasswordWithCodeRequest):
    reset_password_with_code(request.email, request.code, request.new_password)
    return {"status": "password updated"}


@app.delete("/account")
def route_delete_account(
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
):
    # App data must go first — once the auth user is deleted there's no
    # user_id left to scope the cleanup query to.
    delete_all_user_data(client, current_user_id)
    delete_own_account(credentials.credentials)
    return {"status": "deleted"}


# ============================================================
# VOCAB LISTS
# ============================================================

@app.post("/save-list")
def route_save_list(
    request: SaveListRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    # Not request itself — SaveListRequest also carries pairs, and
    # VocabListMeta.model_dump() (used by create_list/update_list to build
    # the insert/update payload) would then include a "pairs" key that
    # doesn't belong in the vocab_lists table.
    meta = VocabListMeta(
        name=request.name,
        source=request.source,
        source_language=request.source_language,
        target_language=request.target_language,
        list_type=request.list_type,
    )
    list_id = save_list_if_valid(client, current_user_id, meta, request.pairs)
    return {"list_id": list_id}


@app.get("/lists")
def route_get_user_lists(current_user_id: str = Depends(get_current_user_id), client=Depends(get_db_client)):
    lists = get_user_lists(client, current_user_id)
    return {"lists": lists}


@app.get("/lists/{list_id}")
def route_get_list(
    list_id: str,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    list_data = get_list_with_pairs(client, list_id, current_user_id)
    if list_data is None:
        raise HTTPException(status_code=404, detail="List not found")
    return list_data


@app.delete("/lists/{list_id}")
def route_delete_list(
    list_id: str,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    deleted = delete_list_and_pairs(client, list_id, current_user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="List not found")
    return {"status": "deleted"}


@app.patch("/lists/{list_id}")
def route_rename_list(
    list_id: str,
    request: RenameListRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    renamed = rename_list(client, list_id, current_user_id, request.name)
    if not renamed:
        raise HTTPException(status_code=404, detail="List not found")
    return {"status": "renamed"}


@app.get("/me/profile")
def route_get_profile(current_user_id: str = Depends(get_current_user_id), client=Depends(get_db_client)):
    profile = get_user_profile(client, current_user_id)
    return {
        "learning_source_language": profile["learning_source_language"] if profile else None,
        "learning_target_language": profile["learning_target_language"] if profile else None,
    }


@app.patch("/me/profile")
def route_update_profile(
    request: UpdateProfileRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    # Null learning_target_language beforehand means this is the user's
    # first time ever setting a learning pair — that's the signal (not a
    # separate onboarding flag) for whether to also generate the starter
    # lists, if any are configured (see STARTER_CATEGORIES; currently none,
    # since lists are opt-in from Essentials). Changing an already-set pair
    # later is just a preference update, not a reason to regenerate lists.
    existing = get_user_profile(client, current_user_id)
    is_first_time = existing is None or existing.get("learning_target_language") is None

    upsert_user_profile(client, current_user_id, request.source_language, request.target_language)

    generated = is_first_time and bool(STARTER_CATEGORIES)
    if generated:
        generate_and_save_sample_lists(client, current_user_id, request.source_language, request.target_language)

    return {"status": "updated", "generated_sample_lists": generated}


@app.post("/sample-lists")
def route_generate_sample_list(
    request: GenerateSampleListRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    if request.category not in SAMPLE_CATEGORY_META:
        raise HTTPException(status_code=400, detail="Unknown sample list category")
    try:
        list_id = generate_and_save_sample_list(
            client, current_user_id, request.category, request.source_language, request.target_language
        )
    except ValueError as exc:
        # The tables don't cover this category / language pair.
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"list_id": list_id}


# Suggestions fire as people type, so cap how often one user can ask.
translate_limiter = RateLimiter(max_calls=30, window_seconds=60)


@app.post("/translate-word")
def route_translate_word(
    request: TranslateWordRequest, http_request: Request, current_user_id: str = Depends(get_current_user_id_cached)
):
    word = " ".join(request.word.split())
    if not word or len(word) > MAX_WORD_LENGTH:
        raise HTTPException(status_code=400, detail="Invalid word")
    if request.source_language not in LANGUAGE_CODES or request.target_language not in LANGUAGE_CODES:
        raise HTTPException(status_code=400, detail="Unknown language")
    translate_limiter.check(current_user_id)
    start = time.perf_counter()
    translation = translate_word(word, request.source_language, request.target_language)
    # Timing for slow-chip investigations: auth is the Supabase login check
    # (hit = remembered, so free), model is the translation call itself
    # (about 0 when the word was already remembered). Request size and network
    # time before/after the server are not included.
    print(
        f"TRANSLATE_TIMING auth={getattr(http_request.state, 'auth_note', '?')} model={time.perf_counter() - start:.2f}s",
        flush=True,
    )
    return {"translation": translation}


@app.get("/essentials")
def route_get_essentials_catalog(target_language: str):
    # No login: the Essentials screen for a target language. Each language has
    # its own catalog, so the app draws its cards from this instead of a
    # fixed list.
    return {"categories": essentials_for(target_language)}


@app.get("/essentials/{category}")
def route_get_essentials_list(category: str, source_language: str, target_language: str):
    # No login: lets someone without an account quiz an Essentials list. It
    # only reads the static tables (nothing is saved or generated), so it is
    # free to serve; the app holds the pairs in memory for the quiz.
    if category not in SAMPLE_CATEGORY_META:
        raise HTTPException(status_code=400, detail="Unknown sample list category")
    list_type = SAMPLE_CATEGORY_META[category][1]
    name = category_name(category, target_language)
    try:
        pairs = generate_sample_pairs(category, source_language, target_language)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"name": name, "list_type": list_type, "pairs": pairs}


# ============================================================
# SPEAKER BUTTON AUDIO
# ============================================================
# Clips are shared by all users and cached by (language, voice, normalised
# text). GET only looks a clip up (no login, so signed-out Essentials quizzes
# can play audio that exists); POST generates a missing one (login required,
# per-user and daily limits). The app plays the returned file URL.

@app.get("/tts")
def route_get_tts_clip(language: str, text: str):
    if language not in LANGUAGE_CODES or not normalise_text(text):
        raise HTTPException(status_code=400, detail="Unsupported language or empty text")
    client = get_anon_client()
    clip = find_tts_clip(client, clip_key(language, text))
    if clip is None:
        raise HTTPException(status_code=404, detail="No audio for this word yet")
    return {"key": clip["key"], "url": tts_clip_url(client, clip["path"]), "cached": True}


@app.post("/tts")
def route_create_tts_clip(
    request: SpeakRequest,
    background_tasks: BackgroundTasks,
    current_user_id: str = Depends(get_current_user_id_cached),
    client=Depends(get_db_client),
):
    try:
        return get_or_create_tts_clip(
            client, current_user_id, request.language, request.text, defer=background_tasks.add_task if request.return_audio else None
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except TTSLimitError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    except TTSQuotaError as exc:
        # Gemini itself is over its quota (per minute or per day): not the
        # user's fault and worth retrying later.
        raise HTTPException(status_code=503, detail="Audio is busy right now. Try again in a minute.") from exc


@app.put("/lists/{list_id}")
def route_update_list_pairs(
    list_id: str,
    request: UpdateListPairsRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    updated = update_list_pairs(
        client,
        list_id,
        current_user_id,
        request.source,
        request.source_language,
        request.target_language,
        request.pairs,
        request.list_type,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="List not found")
    return {"status": "updated"}


@app.get("/lists/{list_id}/quiz-pairs")
def route_select_quiz_pairs(
    list_id: str,
    count: int,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    # A plain random spread, no weighting — see select_quiz_pairs_for_list().
    # (Server-side rather than sampled on the phone so a just-saved list's
    # pairs still come back with their database ids, which quiz attempts
    # are recorded against.)
    pairs = select_quiz_pairs_for_list(client, list_id, current_user_id, count)
    if pairs is None:
        raise HTTPException(status_code=404, detail="List not found")
    return {"pairs": pairs}


# Minimum wrong answers in the last quiz before bothering with a Gemini call
# to find a pattern — fewer than this isn't enough to tell a pattern from a
# couple of unrelated slips.
MIN_WRONG_ANSWERS_FOR_INSIGHT = 3


@app.get("/lists/{list_id}/quiz-insight")
def route_get_quiz_insight(
    list_id: str,
    count: int,
    # The language the learner reads the app in — the feedback message is
    # written in this, not in the language they're studying.
    language: str = "English",
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    data = get_last_quiz_evidence(client, list_id, current_user_id)
    if data is None:
        raise HTTPException(status_code=404, detail="List not found")

    wrong, correct = split_quiz_evidence(data["attempts"])
    if len(wrong) < MIN_WRONG_ANSWERS_FOR_INSIGHT:
        return {"available": False, "message": None, "examples": [], "focus": None, "targeted_pair_ids": []}

    analysis = analyze_last_quiz(
        wrong, correct, data["all_pairs"], data["target_language"], count, language
    )
    return {
        "available": True,
        "message": analysis["message"],
        "examples": analysis["examples"],
        "focus": analysis["focus"] or None,
        "targeted_pair_ids": analysis["targeted_pair_ids"],
    }


@app.get("/lists/{list_id}/quiz-history")
def route_get_quiz_history(
    list_id: str,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    history = get_quiz_history_for_list(client, list_id, current_user_id)
    return {"history": history}


# ============================================================
# QUESTION GENERATION
# ============================================================

@app.post("/generate-questions")
def route_generate_question_batch(request: GenerateQuestionsRequest):
    result = generate_question_batch(
        request.pairs,
        request.source_language,
        request.target_language,
        request.batch_size,
        request.level,
        request.verb_tenses,
        request.flip,
        request.focus,
        request.list_type,
        request.verb_mode,
    )
    return result


# ============================================================
# QUIZ SESSIONS — persisted, resumable quiz progress
# ============================================================

@app.post("/quiz-sessions")
def route_create_quiz_session(
    request: CreateQuizSessionRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    session_id = create_quiz_session(
        client, current_user_id, request.list_id, request.questions, request.verb_tenses
    )
    return {"session_id": session_id}


@app.patch("/quiz-sessions/{session_id}")
def route_update_quiz_session(
    session_id: str,
    request: UpdateQuizSessionRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    update_quiz_session(client, session_id, current_user_id, request.current_index, request.status)
    return {"status": "updated"}


@app.get("/quiz-sessions")
def route_get_active_sessions(current_user_id: str = Depends(get_current_user_id), client=Depends(get_db_client)):
    sessions = get_active_sessions(client, current_user_id)
    return {"sessions": sessions or []}


@app.get("/quiz-sessions/completed")
def route_get_completed_sessions(
    current_user_id: str = Depends(get_current_user_id), client=Depends(get_db_client)
):
    return {"sessions": get_completed_sessions(client, current_user_id)}


@app.delete("/quiz-sessions/{session_id}")
def route_delete_quiz_session(
    session_id: str,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    delete_quiz_session(client, session_id, current_user_id)
    return {"status": "deleted"}


@app.delete("/quiz-sessions/stale/cleanup")
def route_delete_stale_sessions(current_user_id: str = Depends(get_current_user_id), client=Depends(get_db_client)):
    # Opt-in, triggered from the frontend only when the user has enabled
    # "auto-delete old quizzes" in Settings — see delete_stale_completed_sessions.
    delete_stale_completed_sessions(client, current_user_id)
    return {"status": "deleted"}


@app.post("/quiz-attempts")
def route_create_attempt(
    request: CreateAttemptRequest,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    create_quiz_attempt(
        client,
        current_user_id,
        request.session_id,
        request.vocab_pair_id,
        request.question_text,
        request.skill_category,
        request.was_correct,
        request.user_answer,
        request.correct_answer,
        request.tense,
        request.used_tense_hint,
    )
    return {"status": "recorded"}


@app.get("/quiz-sessions/{session_id}/attempts")
def route_get_session_attempts(
    session_id: str,
    current_user_id: str = Depends(get_current_user_id),
    client=Depends(get_db_client),
):
    attempts = get_attempts_for_session(client, session_id, current_user_id)
    return {"attempts": attempts}
