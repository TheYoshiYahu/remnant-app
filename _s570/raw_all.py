"""S570 - every verse of the King James USFX source run through restore.py; writes {ref: restored} to the path given. Used before and after a rule change to see exactly which verses moved."""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "restoration-pipeline"))
import parse_canon as pc
from restore import Restorer
R = Restorer()
usfx = open(pc.USFX_PATH, encoding="utf-8").read(); secs = pc._split_books(usfx)
out = {}; rawd = {}
for code, title, slug in pc.PROTESTANT_66:
    sec = secs[code]; cm = list(pc._CHAPTER_RE.finditer(sec))
    for i, m in enumerate(cm):
        body = sec[m.end(): cm[i+1].start() if i+1 < len(cm) else len(sec)]
        vm = list(pc._VERSE_OPEN_RE.finditer(body))
        for j, x in enumerate(vm):
            k = pc._clean_usfx_verse(body[x.end(): vm[j+1].start() if j+1 < len(vm) else len(body)])
            ref = f"{slug} {m.group(1)}:{x.group(1)}"; rawd[ref] = k; out[ref] = R.restore_text(k)
json.dump({"raw": rawd, "out": out}, open(sys.argv[1], "w"), ensure_ascii=False)
print(len(out))
