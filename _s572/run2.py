import json, re
from playwright.sync_api import sync_playwright
import importlib.util,sys
src=open('run.py').read().split("def text(page)")[0]
exec(src)
B="http://127.0.0.1:5173"
def verses(page,wait=3500):
    page.wait_for_timeout(wait)
    t=re.sub(r"\s+"," ",page.inner_text("body"))
    return sorted(set(re.findall(r"TESTVERSE (\S+ \d+):\d+",t))), ("Sign in" in t), t
def keys(page):
    return page.evaluate("""()=>new Promise(r=>{const q=indexedDB.open('rop-content-cache');q.onsuccess=()=>{try{const g=q.result.transaction('content').objectStore('content').getAllKeys();g.onsuccess=()=>r(g.result)}catch(e){r([])}};q.onerror=()=>r([])})""")
with sync_playwright() as pw:
    br=pw.chromium.launch()
    for name,tier in (("SIGNED-OUT",None),("MEMBER",'complete_study')):
        print("\n=====",name)
        ctx=br.new_context(viewport=dict(width=390,height=844))
        state=dict(offline=False,tier=tier,log=[],shift=0)
        ctx.route("**/*",make_handler(state))
        page=ctx.new_page()
        page.goto(B+"/read"); v,si,_=verses(page); print("online /read:",v,"| 'Sign in' on screen:",si)
        # dismiss sacred-name modal if present
        try: page.get_by_text("Yahuah (LORD)",exact=False).first.click(timeout=2000)
        except Exception as e: print(" modal click:",str(e)[:60])
        page.goto(B+"/settings"); page.wait_for_timeout(2500)
        sw=page.get_by_role("switch",name="Keep available offline")
        print("switch count:",sw.count())
        if sw.count():
            sw.first.scroll_into_view_if_needed(); sw.first.click(); page.wait_for_timeout(6000)
        man=page.evaluate("()=>localStorage.getItem('rop_offline_manifest_v1')"); print("manifest:",man)
        k=keys(page); print("cache keys:",len(k)); print("  ",[x for x in k][:40])
        print("snapshot:",page.evaluate("()=>localStorage.getItem('rop_last_me_v1')"))
        # ---- no signal, cold open
        state["offline"]=True
        page.goto(B+"/read"); v,si,t=verses(page); print("NO SIGNAL cold open /read:",v,"| 'Sign in':",si)
        if not v: print("   body:",t[:400])
        # pick chapter 2 via URL forms
        for u in ("/read?book=exodus&chapter=2","/read?book=1-enoch&chapter=1","/read?book=genesis&chapter=1"):
            page.goto(B+u); v,si,t=verses(page,2500); print(f"NO SIGNAL {u}:",v)
        if tier:
            # 31 days later, still no signal
            ctx.add_init_script("(()=>{const n=Date.now.bind(Date);Date.now=()=>n()+31*86400000;})()")
            page.goto(B+"/read?book=genesis&chapter=2"); v,si,t=verses(page); print("NO SIGNAL +31 days genesis 2:",v)
            page.goto(B+"/read?book=1-enoch&chapter=1"); v,si,t=verses(page); print("NO SIGNAL +31 days 1-enoch 1:",v, "| body:",t[-300:])
            # back online, server confirms: opens again
            state["offline"]=False
            page.goto(B+"/read"); v,si,t=verses(page); print("ONLINE again (+31d clock) /read:",v,"| 'Sign in':",si)
            state["offline"]=True
            page.goto(B+"/read?book=1-enoch&chapter=1"); v,si,t=verses(page); print("NO SIGNAL after fresh check 1-enoch 1:",v)
            # server answers 401 (signed out)
            state["offline"]=False; state["tier"]=None
            page.goto(B+"/read"); verses(page,2500); print("after 401, snapshot:",page.evaluate("()=>localStorage.getItem('rop_last_me_v1')"),"last_tier:",page.evaluate("()=>localStorage.getItem('rop_last_tier')"))
            state["offline"]=True
            page.goto(B+"/read?book=1-enoch&chapter=1"); v,si,t=verses(page); print("NO SIGNAL after sign-out 1-enoch 1:",v)
            page.goto(B+"/read?book=genesis&chapter=2"); v,si,t=verses(page); print("NO SIGNAL after sign-out genesis 2:",v)
        ctx.close()
    br.close()
