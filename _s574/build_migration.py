"""S574: one migration for the whole live-text pass: the 258 of S573, every remaining old
verb form (615 forms, modernizer list VERB_ENDINGS_S574), and the 32 New Testament verses
that go back to the Name. Reads the diff that _s573/cmp.py writes (run it first, pointing its
output at /tmp/s574/diff.json). Writes data-schema/migrations/session574_live_text.sql and
_s574/changed_verses.txt (every verse, old -> new)."""
import json,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=json.load(open('/tmp/s574/diff.json'))
for r in rows: assert r['built'] and r['target'] and r['built']!=r['target']
q=lambda s:"$s574$"+s+"$s574$"
vals=",\n".join("('%s',%d,%d,%s,%s)"%(r['k'][0],r['k'][1],r['k'][2],q(r['target']),q(r['built'])) for r in rows)
n=len(rows)
sql=f"""-- =====================================================================
-- Session 574 migration, 2026-12-03. Replaces session573_last_sweep.sql (do not run that one).
-- {n} verses of the 66 books, one pass:
--   * the 258 of S573 (old verb endings the S149 sweep never sent up; the noun "art"; Obadiah 1:5),
--   * every other old verb form left in the live text (aileth -> ails, selleth -> sells,
--     thou fleddest -> you fled ...; 615 forms, names and nouns left alone),
--   * 32 New Testament verses back to "Yahuah (Lord)" by his written rule (the Name quoted
--     from the Old Testament, or the Father spoken to or of): Luke 13:35, 19:38, Acts 22:16 ...
-- Each row is changed only if it still reads exactly the old text. Idempotent.
-- Verses only; ids untouched; no card is touched.
-- Run:  python3 api/apply_migration.py data-schema/migrations/session574_live_text.sql
-- =====================================================================
BEGIN;
CREATE TEMP TABLE _s574(slug TEXT, ch INT, vs INT, old TEXT, new TEXT) ON COMMIT DROP;
INSERT INTO _s574 VALUES
{vals};
DO $do574$
DECLARE tv INT; lv INT;
BEGIN
  UPDATE verses v SET text = r.new
    FROM chapters c JOIN books b ON b.id = c.book_id JOIN _s574 r ON r.slug = b.slug AND r.ch = c.chapter_number
   WHERE v.chapter_id = c.id AND v.verse_number = r.vs AND v.text = r.old;
  GET DIAGNOSTICS tv = ROW_COUNT;
  SELECT count(*) INTO lv FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id
    JOIN _s574 r ON r.slug = b.slug AND r.ch = c.chapter_number AND r.vs = v.verse_number WHERE v.text = r.old;
  RAISE NOTICE 'S574 live text: verses changed: %  (expected {n} on the first run, 0 on a second)  | still in the old form: %', tv, lv;
END $do574$;
COMMIT;
"""
open(A+'/data-schema/migrations/session574_live_text.sql','w').write(sql)
with open(A+'/_s574/changed_verses.txt','w') as f:
    f.write(f"S574: {n} verses, live text now -> after the migration\n\n")
    for r in rows:
        f.write("%s %d:%d\n  NOW:   %s\n  AFTER: %s\n\n"%(r['k'][0],r['k'][1],r['k'][2],r['target'],r['built']))
print(n,'rows written')
