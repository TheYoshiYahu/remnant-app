#!/usr/bin/env python3
"""S573: read every book's verse text from the live database (READ ONLY: one SELECT), save it
OUTSIDE the app folder (_s573/server_text/, kept out of git: the restored books are paid
books and must never ship inside the app), and compare it verse by verse with the Mac's
files in source-texts/parsed/.

Run on the Mac:   python3 ~/Desktop/App/_s573/pull_server_text.py
Prints one line per file; the differing verses go to _s573/restored_report.json."""
import asyncio, json, os, ssl, sys, glob, collections
from urllib.parse import urlparse, unquote
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(A, "api")); sys.dont_write_bytecode = True
from apply_migration import load_database_url
import asyncpg

async def pull():
    u = urlparse(load_database_url())
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    conn = await asyncpg.connect(host=u.hostname, port=u.port or 5432,
        user=unquote(u.username) if u.username else None, password=unquote(u.password) if u.password else None,
        database=u.path.lstrip("/"), ssl=ctx, timeout=30)
    try:
        return await conn.fetch("""SELECT e.slug AS edition, b.slug AS book, c.chapter_number AS ch, v.verse_number AS vs, v.text
            FROM verses v JOIN chapters c ON c.id = v.chapter_id JOIN books b ON b.id = c.book_id
            JOIN editions e ON e.id = b.edition_id ORDER BY e.id, b.id, c.chapter_number, v.verse_number""")
    finally:
        await conn.close()

rows = asyncio.run(pull())
out = os.path.join(A, "_s573", "server_text"); os.makedirs(out, exist_ok=True)
by_ed = collections.defaultdict(list); srv = collections.defaultdict(dict)
for r in rows:
    by_ed[r["edition"]].append([r["book"], r["ch"], r["vs"], r["text"]])
    srv[r["book"]][(r["ch"], r["vs"])] = r["text"]          # book slugs are looked up across editions
for ed, lst in by_ed.items():
    json.dump(lst, open(os.path.join(out, ed + ".json"), "w"), ensure_ascii=False)
print("server: %d verses in %d editions: %s" % (len(rows), len(by_ed), ", ".join("%s %d" % (e, len(l)) for e, l in by_ed.items())))
rep = {}
for p in sorted(glob.glob(os.path.join(A, "source-texts", "parsed", "*.json"))):
    name = os.path.basename(p)
    if name in ("canon.json",): continue                      # old wording on purpose; proved through the modernizer (_s573/cmp.py)
    try: d = json.load(open(p))
    except Exception: continue
    if not (isinstance(d, dict) and "books" in d): continue
    n = both = 0; diff = []; nobook = []
    for b in d["books"]:
        s = srv.get(b["book_id"])
        if s is None: nobook.append(b["book_id"]); continue
        for c in b["chapters"]:
            for v in c["verses"]:
                n += 1; t = s.get((c["number"], v["number"]))
                if t is None: continue
                both += 1
                if t != v["text"]: diff.append({"book": b["book_id"], "chapter": c["number"], "verse": v["number"], "server": t, "file": v["text"]})
    onserver = sum(len(srv[b["book_id"]]) for b in d["books"] if b["book_id"] in srv)
    print("%-36s file verses %6d | on server %6d | in both %6d | DIFFER %5d in %d chapters%s" % (name, n, onserver, both, len(diff),
          len({(x["book"], x["chapter"]) for x in diff}), (" | books not on the server: " + ", ".join(nobook)) if nobook else ""))
    rep[name] = diff
json.dump(rep, open(os.path.join(A, "_s573", "restored_report.json"), "w"), ensure_ascii=False, indent=1)
print("details: _s573/restored_report.json")
