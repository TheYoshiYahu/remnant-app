import json, re, os
from playwright.sync_api import sync_playwright
src=open('run.py').read().split("def text(page)")[0]; exec(src)
B="http://127.0.0.1:5173"; D="/tmp/s572/dist/offline"
os.makedirs(D+"/canon",exist_ok=True)
g=books("free")[0]
detail={str(n):dict(book=g,chapter=chap(n),chapter_intro=None,verses=[dict(id=n*100+i,verse_number=i,text=f"TESTVERSE genesis {n}:{i} PACKED copy.") for i in (1,2,3)]) for n in (1,2)}
json.dump(dict(chapters=dict(book=g,chapters=[chap(1),chap(2)]),detail=detail),open(D+"/canon/genesis.json","w"))
json.dump(books("free"),open(D+"/books.json","w"))
def verses(page,wait=3500):
    page.wait_for_timeout(wait); t=re.sub(r"\s+"," ",page.inner_text("body"))
    return sorted(set(re.findall(r"TESTVERSE (\S+ \d+):\d+ (\w+)",t))), t
with sync_playwright() as pw:
    br=pw.chromium.launch(); ctx=br.new_context(viewport=dict(width=390,height=844))
    state=dict(offline=True,tier=None,log=[]); ctx.route("**/*",make_handler(state)); page=ctx.new_page()
    errs=[]; page.on("pageerror",lambda e: errs.append(str(e)[:200]))
    page.goto(B+"/read"); v,t=verses(page); print("FIRST LAUNCH, NO SIGNAL /read:",v); print("  books in menu:", [b for b in ("Genesis","Exodus","1 Enoch") if b in t])
    page.goto(B+"/read?book=genesis&chapter=2"); v,t=verses(page); print("NO SIGNAL genesis 2:",v)
    page.goto(B+"/read?book=exodus&chapter=1"); v,t=verses(page); print("NO SIGNAL exodus 1 (not in this test pack):",v,"| plain message:", "No connection, and this chapter is not saved" in t)
    state["offline"]=False
    page.goto(B+"/read?book=genesis&chapter=2"); v,t=verses(page); print("ONLINE genesis 2 (live replaces packed):",v)
    print("pageerrors:",errs)
    br.close()
