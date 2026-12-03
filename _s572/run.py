import json, re, sys
from playwright.sync_api import sync_playwright
API="api.bible.remnantofpromise.org"
def book(i,slug,title,tier="free",locked=False,ed="canon",cat="canon"):
    return dict(id=i,slug=slug,title=title,short_title=None,canonical_order=i,witness_category=cat,tier_required=tier,locked=locked,abstract=None,edition_slug=ed)
def books(tier):
    paid = tier!="free"
    return [book(1,"genesis","Genesis"),book(2,"exodus","Exodus"),book(200,"1-enoch","1 Enoch","extras",not paid,"enoch","pseudepigrapha")]
def chap(n): return dict(id=n,chapter_number=n,chapter_title=None,verse_count=3)
def make_handler(state):
    def h(route):
        url=route.request.url
        if "127.0.0.1" in url: return route.continue_()
        state["log"].append(("OFF " if state["offline"] else "ON  ")+route.request.method+" "+url.split("/v1")[-1][:90] if API in url else "EXT "+url[:80])
        if state["offline"] or API not in url: return route.abort("internetdisconnected")
        p=url.split("/v1",1)[1].split("?")[0]; tier=state["tier"]
        def js(o,code=200): return route.fulfill(status=code,content_type="application/json",body=json.dumps(o),headers={"access-control-allow-origin":"http://127.0.0.1:5173","access-control-allow-credentials":"true"})
        if route.request.method=="OPTIONS": return route.fulfill(status=204,headers={"access-control-allow-origin":"http://127.0.0.1:5173","access-control-allow-credentials":"true","access-control-allow-headers":"*","access-control-allow-methods":"*"})
        if p=="/subscriptions/me":
            if tier is None: return js({"detail":"no"},401)
            return js(dict(status="active",tier=tier,cadence="monthly",is_founder_pricing=False,is_promo_subscriber=False,locked_price_cents=None,current_period_end=None,cancel_at_period_end=False))
        if p=="/content-version": return js({"version":"v1"})
        if p=="/books": return js(books(tier or "free"))
        m=re.match(r"/books/([^/]+)/chapters$",p)
        if m:
            b=[x for x in books(tier or "free") if x["slug"]==m.group(1)][0]; return js(dict(book=b,chapters=[chap(1),chap(2)]))
        m=re.match(r"/books/([^/]+)/chapters/(\d+)$",p)
        if m:
            b=[x for x in books(tier or "free") if x["slug"]==m.group(1)][0]; n=int(m.group(2))
            if b["locked"]: return js({"detail":"locked"},404)
            return js(dict(book=b,chapter=chap(n),chapter_intro=None,verses=[dict(id=n*100+i,verse_number=i,text=f"TESTVERSE {b['slug']} {n}:{i} In the beginning Elohim (God) created.") for i in (1,2,3)]))
        return js({"detail":"nf"},404 if route.request.method=="GET" else 401)
    return h
def text(page):
    page.wait_for_timeout(3500)
    t=page.inner_text("body")
    return re.sub(r"\s+"," ",t)
def show(label,page,state):
    t=text(page)
    v=re.findall(r"TESTVERSE \S+ \d+:\d+",t)
    print(f"\n## {label}\n url={page.url}\n verses_on_screen={v}\n body[:500]={t[:500]!r}")
with sync_playwright() as pw:
    br=pw.chromium.launch()
    for name,tier in (("SIGNED-OUT",None),("PAID complete_study","complete_study")):
        ctx=br.new_context(viewport=dict(width=390,height=844))
        state=dict(offline=False,tier=tier,log=[])
        ctx.route("**/*",make_handler(state))
        page=ctx.new_page()
        errs=[]; page.on("pageerror",lambda e: errs.append(str(e)[:200]))
        if tier is None:
            # A: first ever launch, no signal
            state["offline"]=True
            page.goto("http://127.0.0.1:5173/"); show(f"{name} A1 first launch, no signal, /",page,state)
            page.goto("http://127.0.0.1:5173/read"); show(f"{name} A2 first launch, no signal, /read",page,state)
            state["offline"]=False
        page.goto("http://127.0.0.1:5173/read"); show(f"{name} B online /read",page,state)
        page.goto("http://127.0.0.1:5173/read"); show(f"{name} B2 online second load (cache now scoped)",page,state)
        ls=page.evaluate("()=>Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k).slice(0,60)]))")
        print(" localStorage keys:",sorted(ls.keys())); print(" rop_last_tier=",ls.get("rop_last_tier"))
        state["offline"]=True; state["log"].clear()
        page.goto("http://127.0.0.1:5173/read"); show(f"{name} C offline reload /read",page,state)
        for path in ("/settings","/journal","/today","/calendar","/pricing","/plans","/search"):
            page.goto("http://127.0.0.1:5173"+path); show(f"{name} D offline {path}",page,state)
        print(" pageerrors:",errs[:5])
        idb=page.evaluate("""()=>new Promise(r=>{const q=indexedDB.open('rop-content-cache');q.onsuccess=()=>{try{const g=q.result.transaction('content').objectStore('content').getAllKeys();g.onsuccess=()=>r(g.result)}catch(e){r(String(e))}};q.onerror=()=>r('err')})""")
        print(" cache keys:",idb)
        ctx.close()
    br.close()
