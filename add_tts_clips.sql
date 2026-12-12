-- Shared text-to-speech clips for the app's speaker button.
-- Run once in the Supabase SQL editor.
--
-- tts_clips: one row per generated clip, shared by every user. It stores the
-- word and where its audio file lives, and deliberately NO user id.
-- tts_requests: a log of Gemini calls (one row per attempt, failed or not),
-- used only to enforce the per-user and per-day limits; it does have a user id.
-- The audio files go in the public Storage bucket "tts".

CREATE TABLE IF NOT EXISTS tts_clips (
  key text PRIMARY KEY,          -- sha256 of (language, voice, normalised text)
  language text NOT NULL,
  voice text NOT NULL,
  text text NOT NULL,            -- normalised: trimmed, NFC, lowercase, accents kept
  path text NOT NULL,            -- file path inside the "tts" bucket
  seconds real,
  created_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE tts_clips ENABLE ROW LEVEL SECURITY;

-- Anyone may look a clip up (the app lets signed-out people play Essentials
-- audio that already exists); only signed-in users may add one, and nobody
-- may edit or delete through the API.
CREATE POLICY "read clips" ON tts_clips FOR SELECT USING (true);
CREATE POLICY "add clips" ON tts_clips FOR INSERT TO authenticated WITH CHECK (true);

GRANT SELECT ON public.tts_clips TO anon, authenticated;
GRANT INSERT ON public.tts_clips TO authenticated;


CREATE TABLE IF NOT EXISTS tts_requests (
  id bigserial PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  kind text NOT NULL DEFAULT 'user',   -- 'user' (typed word) or 'batch' (Essentials pre-generation)
  created_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE tts_requests ENABLE ROW LEVEL SECURITY;

CREATE POLICY "log own requests" ON tts_requests
  FOR INSERT TO authenticated WITH CHECK (auth.uid() = user_id);

GRANT INSERT ON public.tts_requests TO authenticated;
GRANT USAGE, SELECT ON SEQUENCE public.tts_requests_id_seq TO authenticated;


-- Today's counts (Gemini's daily quota resets at midnight Pacific time):
-- how many requests this user made, and how many everyone made. A function
-- because the second number needs to see other users' rows, which row-level
-- security hides from a normal query. It returns counts only.
CREATE OR REPLACE FUNCTION tts_usage_today()
RETURNS TABLE (user_count integer, total_count integer, batch_count integer)
LANGUAGE sql SECURITY DEFINER SET search_path = public AS $$
  SELECT
    (count(*) FILTER (WHERE user_id = auth.uid() AND kind = 'user'))::integer,
    count(*)::integer,
    (count(*) FILTER (WHERE kind = 'batch'))::integer
  FROM tts_requests
  WHERE (created_at AT TIME ZONE 'America/Los_Angeles')::date
      = (now() AT TIME ZONE 'America/Los_Angeles')::date;
$$;

GRANT EXECUTE ON FUNCTION tts_usage_today() TO authenticated;


-- The audio bucket: public read (the app downloads clips by URL), signed-in
-- users can add files.
INSERT INTO storage.buckets (id, name, public)
VALUES ('tts', 'tts', true)
ON CONFLICT (id) DO NOTHING;

CREATE POLICY "add tts files" ON storage.objects
  FOR INSERT TO authenticated WITH CHECK (bucket_id = 'tts');
