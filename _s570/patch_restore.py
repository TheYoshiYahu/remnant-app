#!/usr/bin/env python3
"""S570 (Dec 3 2026, Yoshi's yes) - restore.py: the three verses where the King James prints the Name as a bare small-caps GOD
(Genesis 6:5, 2 Samuel 12:22) or as THE LORD THY GOD in capitals (Deuteronomy 28:58). Adds two rules and six tests."""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "restoration-pipeline", "restore.py")
s = open(P, encoding="utf-8").read()
if "yahuah_GOD_caps" in s: sys.exit("already patched")
a = '''    # "the LORD thy God" / "the Lord thy God" (2nd singular)
    Rule(
        name="yahuah_elohayka",'''
assert s.count(a) == 1
s = s.replace(a, '''    # S570: "THE LORD THY GOD" set all in capitals (Deuteronomy 28:58, "this
    # glorious and fearful name"). Was coming out "THE Yahuah (LORD) THY GOD".
    Rule(
        name="yahuah_elohayka_caps",
        pattern=re.compile(rf"{LB}THE\\s+LORD\\s+THY\\s+GOD{RB}"),
        replacement=r"Yahuah Elohayka (THE LORD THY GOD)",
    ),
''' + a)
a = '''        replacement=r"Yahuah Adonai (GOD the Lord)",
    ),
'''
assert s.count(a) == 1
s = s.replace(a, a + '''    # S570: a small-caps GOD standing alone is the Name (Genesis 6:5 "And GOD
    # saw", 2 Samuel 12:22 "whether GOD will be gracious"; Hebrew YHWH). Must
    # stay AFTER the Adonai rules above. Acts 17:23 "TO THE UNKNOWN GOD" is an
    # altar inscription in capitals, not the Name, and is left alone.
    Rule(
        name="yahuah_GOD_caps",
        pattern=re.compile(rf"(?<!Yahuah \\(){LB}(?<!UNKNOWN )GOD{RB}(?!\\))"),
        replacement=r"Yahuah (GOD)",
    ),
''')
d = json.load(open(sys.argv[1], encoding="utf-8"))["raw"]     # raw King James verses (raw_all.py)
canon = json.load(open(os.path.join(ROOT, "source-texts", "parsed", "canon.json"), encoding="utf-8"))
ct = {f'{b["book_id"]} {c["number"]}:{v["number"]}': v["text"] for b in canon["books"] for c in b["chapters"] for v in c["verses"]}
lines = ["    # === S570 (2026-12-03) - the Name printed as a bare small-caps GOD, and THE LORD THY GOD in capitals ===",
         "    # Whole verses: input is the King James verse from the USFX source, expected is the verse as canon.json reads."]
for r in ("genesis 6:5", "2-samuel 12:22", "deuteronomy 28:58", "acts 17:23"):
    lines += ["    (", f"        {json.dumps('S570 ' + r)},", f"        {json.dumps(d[r], ensure_ascii=False)},", f"        {json.dumps(ct[r], ensure_ascii=False)},", "    ),"]
for t in ("And Yahuah (GOD) saw that the wickedness of man was great", "this glorious and fearful name, Yahuah Elohayka (THE LORD THY GOD);"):
    lines += ["    (", f"        {json.dumps('S570 idempotent: ' + t[:28])},", f"        {json.dumps(t)},", f"        {json.dumps(t)},", "    ),"]
anchor = "]\\n\\n\\nAPOCRYPHA_MODE_TESTS: list".replace("\\\\n", "\\n")
anchor = "]\n\n\nAPOCRYPHA_MODE_TESTS: list"
assert s.count(anchor) == 1
s = s.replace(anchor, "\n".join(lines) + "\n" + anchor)
open(P, "w", encoding="utf-8").write(s)
print("patched; tests added: 6")
