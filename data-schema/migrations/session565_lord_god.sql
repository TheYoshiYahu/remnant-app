-- =====================================================================
-- Session 565 migration — 2026-12-02 — "Lord GOD" where no "the" stands in front.
-- Yoshi's yes (S565). 27 verses read "Yahuah (Lord) GOD" in parsed/canon.json and
-- "Adonai (Lord) GOD" in the live app; both become "Adonai Yahuah (Lord GOD)":
--   Ezekiel 37:3   O Adonai (Lord) GOD, you know.   -> O Adonai Yahuah (Lord GOD), you know.
--   Genesis 15:2   Yahuah (Lord) GOD, what will ... -> Adonai Yahuah (Lord GOD), what will ...
-- 4 verses read "GOD Yahuah (Lord)" / "GOD Adonai (Lord)"; both become "Yahuah Adonai (GOD the Lord)":
--   Psalm 140:7    O GOD Adonai (Lord), the strength -> O Yahuah Adonai (GOD the Lord), the strength
-- Verses: only the 31 references below, in every edition that carries them. Cards
-- (commentary, cross-reference notes, thread summaries, member notes): the same two
-- phrases wherever a card quotes one of these verses. Nothing else is touched.
-- Rule 10: UPDATE in place; ids untouched. Idempotent: a second run changes 0 rows.
-- Run:  python3 api/apply_migration.py data-schema/migrations/session565_lord_god.sql
-- =====================================================================
BEGIN;
CREATE TEMP TABLE _s565(slug TEXT, ch INT, vs INT) ON COMMIT DROP;
INSERT INTO _s565 VALUES
 ('genesis',15,2),('genesis',15,8),('deuteronomy',3,24),('deuteronomy',9,26),('joshua',7,7),
 ('judges',6,22),('judges',16,28),('2-samuel',7,18),('2-samuel',7,19),('2-samuel',7,20),
 ('2-samuel',7,28),('2-samuel',7,29),('1-kings',8,53),('psalms',69,6),('psalms',71,5),
 ('jeremiah',1,6),('jeremiah',4,10),('jeremiah',14,13),('jeremiah',32,17),('jeremiah',32,25),
 ('ezekiel',4,14),('ezekiel',9,8),('ezekiel',11,13),('ezekiel',20,49),('ezekiel',37,3),
 ('amos',7,2),('amos',7,5),
 ('psalms',68,20),('psalms',109,21),('psalms',140,7),('psalms',141,8);
DO $s565$
DECLARE
  pa TEXT := '(Yahuah|Adonai) \(Lord\) GOD';   ra TEXT := 'Adonai Yahuah (Lord GOD)';
  pb TEXT := 'GOD (Yahuah|Adonai) \(Lord\)';   rb TEXT := 'Yahuah Adonai (GOD the Lord)';
  tv INT; tc INT; tx INT; tt INT; tm INT; lv INT; lc INT; ok INT; ez TEXT; ge TEXT;
BEGIN
  UPDATE verses v
     SET text = regexp_replace(regexp_replace(v.text, pa, ra, 'g'), pb, rb, 'g')
    FROM chapters c JOIN books b ON b.id = c.book_id JOIN _s565 r ON r.slug = b.slug AND r.ch = c.chapter_number
   WHERE v.chapter_id = c.id AND v.verse_number = r.vs AND (v.text ~ pa OR v.text ~ pb);
  GET DIAGNOSTICS tv = ROW_COUNT;
  UPDATE commentary_entries SET body = regexp_replace(regexp_replace(body, pa, ra, 'g'), pb, rb, 'g') WHERE body ~ pa OR body ~ pb;
  GET DIAGNOSTICS tc = ROW_COUNT;
  UPDATE cross_references SET note = regexp_replace(regexp_replace(note, pa, ra, 'g'), pb, rb, 'g') WHERE note ~ pa OR note ~ pb;
  GET DIAGNOSTICS tx = ROW_COUNT;
  UPDATE cross_reference_threads SET summary_md = regexp_replace(regexp_replace(summary_md, pa, ra, 'g'), pb, rb, 'g') WHERE summary_md ~ pa OR summary_md ~ pb;
  GET DIAGNOSTICS tt = ROW_COUNT;
  UPDATE cross_reference_thread_members SET member_note = regexp_replace(regexp_replace(member_note, pa, ra, 'g'), pb, rb, 'g') WHERE member_note ~ pa OR member_note ~ pb;
  GET DIAGNOSTICS tm = ROW_COUNT;

  SELECT count(*) INTO lv FROM verses WHERE text ~ pa OR text ~ pb;
  SELECT (SELECT count(*) FROM commentary_entries WHERE body ~ pa OR body ~ pb)
       + (SELECT count(*) FROM cross_references WHERE note ~ pa OR note ~ pb)
       + (SELECT count(*) FROM cross_reference_threads WHERE summary_md ~ pa OR summary_md ~ pb)
       + (SELECT count(*) FROM cross_reference_thread_members WHERE member_note ~ pa OR member_note ~ pb) INTO lc;
  SELECT count(*) INTO ok FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id
    JOIN _s565 r ON r.slug = b.slug AND r.ch = c.chapter_number AND r.vs = v.verse_number
   WHERE position(ra in v.text) > 0 OR position(rb in v.text) > 0;
  SELECT v.text INTO ez FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id JOIN editions e ON e.id = b.edition_id
   WHERE b.slug = 'ezekiel' AND c.chapter_number = 37 AND v.verse_number = 3 ORDER BY (e.slug = 'canon') DESC, b.id LIMIT 1;
  SELECT v.text INTO ge FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id JOIN editions e ON e.id = b.edition_id
   WHERE b.slug = 'genesis' AND c.chapter_number = 15 AND v.verse_number = 2 ORDER BY (e.slug = 'canon') DESC, b.id LIMIT 1;
  RAISE NOTICE 'S565 Lord GOD — verses changed: %  (of the 31, now in the new form: %)  commentary: %  xref notes: %  thread summaries: %  member notes: %  | verses anywhere still in the old form: %  | cards still in the old form: %', tv, ok, tc, tx, tt, tm, lv, lc;
  RAISE NOTICE 'Ezekiel 37:3 now reads: %', ez;
  RAISE NOTICE 'Genesis 15:2 now reads: %', ge;
END $s565$;
COMMIT;
