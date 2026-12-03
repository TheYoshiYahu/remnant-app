-- =====================================================================
-- Session 529 migration — 2026-11-29 — "Jehovah" removed from the scripture text, parentheses included.
-- Yoshi's ruling (S529): "get rid of that jehovah across the board" -> asked how far -> "Gone everywhere".
--   Exodus 6:3     my name JEHOVAH                -> my name Yahuah
--   Psalm 83:18    alone is JEHOVAH               -> alone is Yahuah
--   Isaiah 12:2, 26:4  Yahuah (LORD) JEHOVAH      -> Yah Yahuah (LORD)      (Hebrew: Yah YHWH)
--   Genesis 22:14  Yahuah Yireh (Jehovah-jireh)   -> Yahuah Yireh
--   Exodus 17:15   Yahuah Nissi (Jehovah-nissi)   -> Yahuah Nissi
--   Judges 6:24    Yahuah Shalom (Jehovah-shalom) -> Yahuah Shalom
-- Applied to verses in every edition and to the cards that quote them (commentary, cross-reference notes,
-- thread summaries, member notes). Only these exact phrases are touched; prose that names Jehovah's
-- Witnesses or the word itself is left alone and counted at the end.
-- Rule 10: UPDATE in place; ids untouched. Idempotent: a second run changes 0 rows.
-- Run:  python3 api/apply_migration.py data-schema/migrations/session529_jehovah_removed.sql
-- =====================================================================
BEGIN;
CREATE TEMP TABLE _s529(ord INT, old_t TEXT, new_t TEXT) ON COMMIT DROP;
INSERT INTO _s529 VALUES
  (1, 'Yahuah (LORD) JEHOVAH', 'Yah Yahuah (LORD)'),
  (2, 'Yahuah (Lord) JEHOVAH', 'Yah Yahuah (Lord)'),
  (3, ' (Jehovah-jireh)', ''),
  (4, ' (Jehovah-nissi)', ''),
  (5, ' (Jehovah-shalom)', ''),
  (6, 'my name JEHOVAH', 'my name Yahuah'),
  (7, 'alone is JEHOVAH', 'alone is Yahuah');
DO $s529$
DECLARE r RECORD; n INT; tv INT := 0; tc INT := 0; tx INT := 0; tt INT := 0; tm INT := 0; lv INT; lc INT;
BEGIN
  FOR r IN (SELECT old_t, new_t FROM _s529 ORDER BY ord) LOOP
    UPDATE verses SET text = replace(text, r.old_t, r.new_t) WHERE position(r.old_t in text) > 0;
    GET DIAGNOSTICS n = ROW_COUNT; tv := tv + n;
    UPDATE commentary_entries SET body = replace(body, r.old_t, r.new_t) WHERE position(r.old_t in body) > 0;
    GET DIAGNOSTICS n = ROW_COUNT; tc := tc + n;
    UPDATE cross_references SET note = replace(note, r.old_t, r.new_t) WHERE position(r.old_t in note) > 0;
    GET DIAGNOSTICS n = ROW_COUNT; tx := tx + n;
    UPDATE cross_reference_threads SET summary_md = replace(summary_md, r.old_t, r.new_t) WHERE position(r.old_t in summary_md) > 0;
    GET DIAGNOSTICS n = ROW_COUNT; tt := tt + n;
    UPDATE cross_reference_thread_members SET member_note = replace(member_note, r.old_t, r.new_t) WHERE position(r.old_t in member_note) > 0;
    GET DIAGNOSTICS n = ROW_COUNT; tm := tm + n;
  END LOOP;
  SELECT count(*) INTO lv FROM verses WHERE text ILIKE '%jehovah%';
  SELECT (SELECT count(*) FROM commentary_entries WHERE body ILIKE '%jehovah%')
       + (SELECT count(*) FROM cross_references WHERE note ILIKE '%jehovah%')
       + (SELECT count(*) FROM cross_reference_threads WHERE summary_md ILIKE '%jehovah%')
       + (SELECT count(*) FROM cross_reference_thread_members WHERE member_note ILIKE '%jehovah%') INTO lc;
  RAISE NOTICE 'S529 Jehovah removed — verses changed: %  commentary: %  xref notes: %  thread summaries: %  member notes: %  | verses still holding the word: %  | cards still holding it (prose): %', tv, tc, tx, tt, tm, lv, lc;
END $s529$;
COMMIT;
