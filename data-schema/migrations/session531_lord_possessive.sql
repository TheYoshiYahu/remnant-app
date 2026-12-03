-- =====================================================================
-- Session 531 migration — 2026-11-29 — the 108 bare possessives restored.
-- Yoshi's ruling (S531): "the LORD’S" -> "Yahuah's (LORD’S)", on the pattern the text
-- already prints for "Elohim's (God’s)" and "Yahuah's (Lord’s)".
--   Lamentations 3:22  It is of the LORD’S mercies   -> It is of Yahuah's (LORD’S) mercies
--   Psalm 24:1         The earth is the LORD’S       -> The earth is Yahuah's (LORD’S)
-- 108 places in 105 verses of the King James canon (same in the modernized text).
-- Applied to verses in every edition and to the cards that quote them. Only the exact
-- phrase is touched. Rule 10: UPDATE in place; ids untouched. Idempotent: a second run changes 0 rows.
-- Run:  python3 api/apply_migration.py data-schema/migrations/session531_lord_possessive.sql
-- =====================================================================
BEGIN;
CREATE TEMP TABLE _s531(ord INT, old_t TEXT, new_t TEXT) ON COMMIT DROP;
INSERT INTO _s531 VALUES
  (1, 'the LORD’S', 'Yahuah''s (LORD’S)'),
  (2, 'The LORD’S', 'Yahuah''s (LORD’S)');
DO $s531$
DECLARE r RECORD; n INT; tv INT := 0; tc INT := 0; tx INT := 0; tt INT := 0; tm INT := 0; lv INT; lc INT;
BEGIN
  FOR r IN (SELECT old_t, new_t FROM _s531 ORDER BY ord) LOOP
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
  SELECT count(*) INTO lv FROM verses WHERE text ~ '(?<!\()LORD[’''][Ss]';
  SELECT (SELECT count(*) FROM commentary_entries WHERE body ~ '(?<!\()LORD[’''][Ss]')
       + (SELECT count(*) FROM cross_references WHERE note ~ '(?<!\()LORD[’''][Ss]')
       + (SELECT count(*) FROM cross_reference_threads WHERE summary_md ~ '(?<!\()LORD[’''][Ss]')
       + (SELECT count(*) FROM cross_reference_thread_members WHERE member_note ~ '(?<!\()LORD[’''][Ss]') INTO lc;
  RAISE NOTICE 'S531 possessives restored — verses changed: %  commentary: %  xref notes: %  thread summaries: %  member notes: %  | verses still holding a bare LORD possessive: %  | cards still holding one: %', tv, tc, tx, tt, tm, lv, lc;
END $s531$;
COMMIT;
