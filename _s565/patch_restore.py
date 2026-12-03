#!/usr/bin/env python3
"""S565 — restore.py: 'Lord GOD' with no 'the' in front, and 'GOD the Lord'. Adds the rules, the head, and 31 verse tests
(input = the King James verse straight from the USFX source, expected = the verse as canon.json must read)."""
import sys, re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "restoration-pipeline"))
P = os.path.join(ROOT, "restoration-pipeline", "restore.py")
s = open(P, encoding="utf-8").read()
if "adonai_yahuah_bare" in s: sys.exit("already patched")

old_rule = '''    Rule(
        name="adonai_yahuah",
        pattern=re.compile(rf"{LB}([Tt]he)\\s+Lord\\s+GOD{RB}"),
        replacement=r"Adonai Yahuah (\\1 Lord GOD)",
    ),
'''
assert s.count(old_rule) == 1
new_rule = old_rule + '''
    # S565 (2026-12-02, Yoshi's yes): "Lord GOD" with NO "the" in front — the
    # prayers and cries ("O Lord GOD", "Ah, Lord GOD!", "Lord GOD, what wilt
    # thou give me"). The rule above needs "the", so in these 27 verses
    # Lord_mixed took "Lord" alone and left a bare small-caps GOD behind:
    # "Yahuah (Lord) GOD". Hebrew is Adonai YHWH, same as "the Lord GOD".
    # Must stay AFTER adonai_yahuah (so "the" is echoed when present) and
    # BEFORE Lord_mixed.
    Rule(
        name="adonai_yahuah_bare",
        pattern=re.compile(rf"{LB}Lord\\s+GOD{RB}"),
        replacement=r"Adonai Yahuah (Lord GOD)",
    ),
    # S565: "GOD the Lord" (Psalms 68:20, 109:21, 140:7, 141:8) — Hebrew is
    # YHWH Adonai, the same two names in the other order. Was coming out
    # "GOD Yahuah (Lord)".
    Rule(
        name="yahuah_adonai",
        pattern=re.compile(rf"{LB}GOD\\s+the\\s+Lord{RB}"),
        replacement=r"Yahuah Adonai (GOD the Lord)",
    ),
'''
s = s.replace(old_rule, new_rule)

old_head = '    "Adonai Yahuah",\n'
assert s.count(old_head) == 1
s = s.replace(old_head, old_head + '    "Yahuah Adonai",   # S565 — "GOD the Lord" (Psalm 68:20 etc.)\n')

old_c = '''    # In the current flattened canon parse this never fires because small-caps
    # GOD is lost. After the Phase D re-parse with <nd> markers preserved,
    # the canon's GOD will be distinguishable from God and this rule activates.
    # Pattern: "Lord GOD" (mixed-case Lord + ALL CAPS GOD). The all-caps GOD
    # is the textual signal for YHWH-in-Adonai-construction in the post-re-parse
    # canon. This rule is dormant until that re-parse lands.
'''
assert s.count(old_c) == 1
s = s.replace(old_c, '''    # Pattern: "Lord GOD" (mixed-case Lord + ALL CAPS GOD). parse_canon.py keeps
    # the source's small caps as capitals (Session 55), so the all-caps GOD is
    # the signal for YHWH in the Adonai construction. Live since that re-parse.
''')

# ---- the 31 verse tests, built from the USFX source and the new canon text
import parse_canon as pc
REFS = [("genesis",15,2),("genesis",15,8),("deuteronomy",3,24),("deuteronomy",9,26),("joshua",7,7),("judges",6,22),
 ("judges",16,28),("2-samuel",7,18),("2-samuel",7,19),("2-samuel",7,20),("2-samuel",7,28),("2-samuel",7,29),("1-kings",8,53),
 ("psalms",69,6),("psalms",71,5),("jeremiah",1,6),("jeremiah",4,10),("jeremiah",14,13),("jeremiah",32,17),("jeremiah",32,25),
 ("ezekiel",4,14),("ezekiel",9,8),("ezekiel",11,13),("ezekiel",20,49),("ezekiel",37,3),("amos",7,2),("amos",7,5),
 ("psalms",68,20),("psalms",109,21),("psalms",140,7),("psalms",141,8)]
usfx = open(pc.USFX_PATH, encoding="utf-8").read()
secs = pc._split_books(usfx); code = {slug: c for c, t, slug in pc.PROTESTANT_66}; title = {slug: t for c, t, slug in pc.PROTESTANT_66}
def raw(slug, ch, v):
    sec = secs[code[slug]]; cm = list(pc._CHAPTER_RE.finditer(sec))
    for i, m in enumerate(cm):
        if int(m.group(1)) == ch:
            body = sec[m.end(): cm[i+1].start() if i+1 < len(cm) else len(sec)]
            vm = list(pc._VERSE_OPEN_RE.finditer(body))
            for j, x in enumerate(vm):
                if x.group(1) == str(v):
                    return pc._clean_usfx_verse(body[x.end(): vm[j+1].start() if j+1 < len(vm) else len(body)])
canon = json.load(open(sys.argv[1], encoding="utf-8"))   # the NEW canon.json
ctext = {(b["book_id"], c["number"], v["number"]): v["text"] for b in canon["books"] for c in b["chapters"] for v in c["verses"]}
lines = ["    # === S565 (2026-12-02) — \"Lord GOD\" with no \"the\", and \"GOD the Lord\" ===",
         "    # Whole verses: input is the King James verse from the USFX source, expected is the",
         "    # verse as canon.json reads. A rebuild that undoes the fix fails here."]
for r in REFS:
    k = raw(*r); e = ctext[r]; assert k and e
    kind = "Adonai Yahuah (Lord GOD)" if "Adonai Yahuah (Lord GOD)" in e else "Yahuah Adonai (GOD the Lord)"
    assert kind in e, r
    lines += ["    (", f"        {json.dumps(f'S565 {title[r[0]]} {r[1]}:{r[2]} — {kind}', ensure_ascii=False)},",
              f"        {json.dumps(k, ensure_ascii=False)},", f"        {json.dumps(e, ensure_ascii=False)},", "    ),"]
lines += ["    (", '        "S565 the Lord GOD still echoes its article (Ezekiel 37:5)",', '        "Thus saith the Lord GOD unto these bones",',
          '        "Thus saith Adonai Yahuah (the Lord GOD) unto these bones",', "    ),",
          "    (", '        "S565 idempotent: Adonai Yahuah (Lord GOD) stays put",', '        "And I answered, O Adonai Yahuah (Lord GOD), thou knowest.",',
          '        "And I answered, O Adonai Yahuah (Lord GOD), thou knowest.",', "    ),",
          "    (", '        "S565 idempotent: Yahuah Adonai (GOD the Lord) stays put",', '        "O Yahuah Adonai (GOD the Lord), the strength of my salvation",',
          '        "O Yahuah Adonai (GOD the Lord), the strength of my salvation",', "    ),"]
anchor = "]\n\n\nAPOCRYPHA_MODE_TESTS: list"
assert s.count(anchor) == 1
s = s.replace(anchor, "\n".join(lines) + "\n" + anchor)
open(P, "w", encoding="utf-8").write(s)
print("patched; tests added:", len(REFS) + 3)
