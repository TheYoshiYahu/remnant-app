"""S573: list the verses where the server is behind the modernizer (run cmp.py first), and
write data-schema/migrations/session573_last_sweep.sql from that list."""
import json,re,difflib,collections,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open('/tmp/s573/diff.json'))
tok=lambda s: re.findall(r"\w[\w'’]*|[^\w\s]",s)
kinds=collections.Counter(); other=[]; rows=[]
for x in d:
    a,b=tok(x['target']),tok(x['built']); ok=True
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': continue
        s,t=' '.join(a[i1:i2]),' '.join(b[j1:j2])
        if re.fullmatch(r"[A-Za-z]+(eth|st)",s): kinds['old verb ending on the server (-eth / -est)']+=1
        elif (s,t)==('are','art'): kinds["noun 'art' reads 'are' on the server"]+=1
        elif (s,t)==('art','are'): kinds["'art' left on the server (Obadiah 1:5)"]+=1
        else: ok=False
    if not ok: other.append(x['k'])
    rows.append({'book':x['k'][0],'chapter':x['k'][1],'verse':x['k'][2],'server_now':x['target'],'would_read':x['built']})
print(len(rows),'verses;',dict(kinds),'; unexplained:',other,'; chapters:',len({(r['book'],r['chapter']) for r in rows}))
json.dump(rows,open(A+'/_s573/server_behind.json','w'),ensure_ascii=False,indent=1)
q=lambda s:"$s573$"+s+"$s573$"
vals=",\n".join("('%s',%d,%d,%s,%s)"%(r['book'],r['chapter'],r['verse'],q(r['server_now']),q(r['would_read'])) for r in rows)
n=len(rows)
sql=f"""-- =====================================================================
-- Session 573 migration, 2026-12-03. NOT TO BE RUN WITHOUT YOSHI'S YES.
-- {n} verses of the 66 books where the live text was left behind by the S149
-- modernizing (the last sweep of -eth / -est verbs never reached the server), plus the
-- four places where the NOUN "art" was turned into "are" (Exodus 30:25, 30:35,
-- 2 Chronicles 16:14, Acts 17:29) and Obadiah 1:5 ("how art you" -> "how are you").
-- Each row is changed only if it still reads exactly the old text. Idempotent.
-- Verses only; ids untouched; no card is touched.
-- Run:  python3 api/apply_migration.py data-schema/migrations/session573_last_sweep.sql
-- =====================================================================
BEGIN;
CREATE TEMP TABLE _s573(slug TEXT, ch INT, vs INT, old TEXT, new TEXT) ON COMMIT DROP;
INSERT INTO _s573 VALUES
{vals};
DO $do573$
DECLARE tv INT; lv INT;
BEGIN
  UPDATE verses v SET text = r.new
    FROM chapters c JOIN books b ON b.id = c.book_id JOIN _s573 r ON r.slug = b.slug AND r.ch = c.chapter_number
   WHERE v.chapter_id = c.id AND v.verse_number = r.vs AND v.text = r.old;
  GET DIAGNOSTICS tv = ROW_COUNT;
  SELECT count(*) INTO lv FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id
    JOIN _s573 r ON r.slug = b.slug AND r.ch = c.chapter_number AND r.vs = v.verse_number WHERE v.text = r.old;
  RAISE NOTICE 'S573 last sweep: verses changed: %  (expected {n} on the first run, 0 on a second)  | still in the old form: %', tv, lv;
END $do573$;
COMMIT;
"""
open(A+'/data-schema/migrations/session573_last_sweep.sql','w').write(sql)
