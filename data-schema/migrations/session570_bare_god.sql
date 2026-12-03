-- =====================================================================
-- Session 570 migration — 2026-12-03 — the three verses where the King James prints
-- the Name as a bare small-caps GOD, or THE LORD THY GOD in capitals. Yoshi's yes (Dec 3).
--   Genesis 6:5        And GOD saw ...                 -> And Yahuah (GOD) saw ...
--   2 Samuel 12:22     whether GOD will be gracious    -> whether Yahuah (GOD) will be gracious
--   Deuteronomy 28:58  THE Yahuah (LORD) THY GOD       -> Yahuah Elohayka (THE LORD THY GOD)
--                      (the live rows may read "THE Adonai (LORD) THY GOD"; both forms are taken)
-- Verses: only these three references, in every edition that carries them. Cards
-- (commentary, cross-reference notes, thread summaries, member notes): the same three
-- phrases wherever a card quotes one of these verses. Nothing else is touched
-- (Acts 17:23 "TO THE UNKNOWN GOD" stays).
-- Rule 10: UPDATE in place; ids untouched. Idempotent: a second run changes 0 rows.
-- Run:  python3 api/apply_migration.py data-schema/migrations/session570_bare_god.sql
-- =====================================================================
BEGIN;
CREATE TEMP TABLE _s570(slug TEXT, ch INT, vs INT) ON COMMIT DROP;
INSERT INTO _s570 VALUES ('genesis',6,5),('2-samuel',12,22),('deuteronomy',28,58);
CREATE FUNCTION pg_temp.s570(t TEXT) RETURNS TEXT LANGUAGE sql IMMUTABLE AS $f$
  SELECT regexp_replace(regexp_replace(regexp_replace(t,
           'And GOD saw that the wickedness', 'And Yahuah (GOD) saw that the wickedness', 'g'),
           'whether GOD will be gracious', 'whether Yahuah (GOD) will be gracious', 'g'),
           'THE (Yahuah|Adonai) \(LORD\) THY GOD', 'Yahuah Elohayka (THE LORD THY GOD)', 'g')
$f$;
DO $s570$
DECLARE
  p TEXT := 'And GOD saw that the wickedness|whether GOD will be gracious|THE (Yahuah|Adonai) \(LORD\) THY GOD';
  tv INT; tc INT; tx INT; tt INT; tm INT; lv INT; lc INT; rec RECORD;
BEGIN
  UPDATE verses v SET text = pg_temp.s570(v.text)
    FROM chapters c JOIN books b ON b.id = c.book_id JOIN _s570 r ON r.slug = b.slug AND r.ch = c.chapter_number
   WHERE v.chapter_id = c.id AND v.verse_number = r.vs AND v.text ~ p;
  GET DIAGNOSTICS tv = ROW_COUNT;
  UPDATE commentary_entries SET body = pg_temp.s570(body) WHERE body ~ p;
  GET DIAGNOSTICS tc = ROW_COUNT;
  UPDATE cross_references SET note = pg_temp.s570(note) WHERE note ~ p;
  GET DIAGNOSTICS tx = ROW_COUNT;
  UPDATE cross_reference_threads SET summary_md = pg_temp.s570(summary_md) WHERE summary_md ~ p;
  GET DIAGNOSTICS tt = ROW_COUNT;
  UPDATE cross_reference_thread_members SET member_note = pg_temp.s570(member_note) WHERE member_note ~ p;
  GET DIAGNOSTICS tm = ROW_COUNT;
  SELECT count(*) INTO lv FROM verses WHERE text ~ p;
  SELECT (SELECT count(*) FROM commentary_entries WHERE body ~ p) + (SELECT count(*) FROM cross_references WHERE note ~ p)
       + (SELECT count(*) FROM cross_reference_threads WHERE summary_md ~ p) + (SELECT count(*) FROM cross_reference_thread_members WHERE member_note ~ p) INTO lc;
  RAISE NOTICE 'S570 bare GOD — verses changed: %  commentary: %  xref notes: %  thread summaries: %  member notes: %  | verses anywhere still in the old form: %  | cards still in the old form: %', tv, tc, tx, tt, tm, lv, lc;
  FOR rec IN SELECT b.slug, c.chapter_number AS ch, v.verse_number AS vs, v.text FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id
            JOIN _s570 s ON s.slug = b.slug AND s.ch = c.chapter_number AND s.vs = v.verse_number ORDER BY b.id LOOP
    RAISE NOTICE '% %:% now reads: %', rec.slug, rec.ch, rec.vs, rec.text;
  END LOOP;
END $s570$;
COMMIT;
