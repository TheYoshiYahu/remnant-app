-- =====================================================================
-- Session 531b migration — 2026-11-29 — the cards catch up with the text.
-- S531 changed the 105 verses and the 63 cards that quote them with the printed form (LORD’S).
-- Other cards quote the same verses with a straight apostrophe or a small s
-- (the LORD'S / the LORD's / the LORD’s). This brings them to the same rendering:
--   the LORD'S house -> Yahuah's (LORD'S) house      (apostrophe and case kept as the card has them)
-- A form already restored — Yahuah's (the LORD's) — is left alone.
-- Also, under the S529 ruling ("Gone everywhere"): "Yahuah (Jehovah)" -> "Yahuah"
-- (one Jasher verse: "the name of Yahuah (Jehovah), but they found it not").
-- Rule 10: UPDATE in place; ids untouched. Idempotent: a second run changes 0 rows.
-- =====================================================================
BEGIN;
DO $s531b$
DECLARE p TEXT := '(?<!\()\m[Tt]he LORD([’''])([Ss])'; rp TEXT := 'Yahuah''s (LORD\1\2)';
        jo TEXT := 'Yahuah (Jehovah)'; jn TEXT := 'Yahuah';
        n INT; tv INT; tc INT; tx INT; tt INT; tm INT; jv INT; jc INT := 0; lv INT; lc INT;
BEGIN
  UPDATE verses SET text = regexp_replace(text, p, rp, 'g') WHERE text ~ p;                                   GET DIAGNOSTICS tv = ROW_COUNT;
  UPDATE commentary_entries SET body = regexp_replace(body, p, rp, 'g') WHERE body ~ p;                       GET DIAGNOSTICS tc = ROW_COUNT;
  UPDATE cross_references SET note = regexp_replace(note, p, rp, 'g') WHERE note ~ p;                         GET DIAGNOSTICS tx = ROW_COUNT;
  UPDATE cross_reference_threads SET summary_md = regexp_replace(summary_md, p, rp, 'g') WHERE summary_md ~ p; GET DIAGNOSTICS tt = ROW_COUNT;
  UPDATE cross_reference_thread_members SET member_note = regexp_replace(member_note, p, rp, 'g') WHERE member_note ~ p; GET DIAGNOSTICS tm = ROW_COUNT;
  UPDATE verses SET text = replace(text, jo, jn) WHERE position(jo in text) > 0;                               GET DIAGNOSTICS jv = ROW_COUNT;
  UPDATE commentary_entries SET body = replace(body, jo, jn) WHERE position(jo in body) > 0;                   GET DIAGNOSTICS n = ROW_COUNT; jc := jc + n;
  UPDATE cross_references SET note = replace(note, jo, jn) WHERE position(jo in note) > 0;                     GET DIAGNOSTICS n = ROW_COUNT; jc := jc + n;
  UPDATE cross_reference_threads SET summary_md = replace(summary_md, jo, jn) WHERE position(jo in summary_md) > 0; GET DIAGNOSTICS n = ROW_COUNT; jc := jc + n;
  UPDATE cross_reference_thread_members SET member_note = replace(member_note, jo, jn) WHERE position(jo in member_note) > 0; GET DIAGNOSTICS n = ROW_COUNT; jc := jc + n;
  SELECT count(*) INTO lv FROM verses WHERE text ~ p;
  SELECT (SELECT count(*) FROM commentary_entries WHERE body ~ p) + (SELECT count(*) FROM cross_references WHERE note ~ p)
       + (SELECT count(*) FROM cross_reference_threads WHERE summary_md ~ p) + (SELECT count(*) FROM cross_reference_thread_members WHERE member_note ~ p) INTO lc;
  RAISE NOTICE 'S531b — possessive: verses %  commentary %  xref notes %  thread summaries %  member notes %  | Yahuah (Jehovah): verses %  cards %  | left: verses %  cards %', tv, tc, tx, tt, tm, jv, jc, lv, lc;
END $s531b$;
COMMIT;
