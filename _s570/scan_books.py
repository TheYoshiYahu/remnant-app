import os,re,zipfile,subprocess,sys,html
ROOT=os.path.expanduser('~/mnt/Desktop')
SKIP=('/_to_delete','/_book_backups','/_maybe_trash','/_yoshi-voice-old','/node_modules','/.git','/_abominations-removed','/App/audio','/App/app/','/Videos','/Photos','/Movie','/.claude','/App/source-texts','/App/data-schema','/App/scratch_','/App/_s4','/App/_s5','/App/_scratch','/App/tts','/App/audio-text')
OLD=re.compile(r"And G(?:OD|od) saw that the wickedness|whether G(?:OD|od) will be gracious|THE (?:Yahuah|Adonai) \(LORD\) THY GOD")
NEW=re.compile(r"And Yahuah \(GOD\) saw that the wickedness|whether Yahuah \(GOD\) will be gracious|Yahuah Elohayka \(THE LORD THY GOD\)")
RAW=re.compile(r"ZZZZNOPE")
def text(p):
    l=p.lower()
    try:
        if l.endswith('.docx'):
            z=zipfile.ZipFile(p); t=''
            for n in z.namelist():
                if n.startswith('word/') and n.endswith('.xml') and ('document' in n or 'footnote' in n or 'endnote' in n):
                    x=z.read(n).decode('utf8','ignore'); x=re.sub(r'</w:p>','\n',x); t+=html.unescape(re.sub(r'<[^>]+>','',x))
            return t
        if l.endswith('.pdf'):
            return subprocess.run(['pdftotext','-q',p,'-'],capture_output=True,timeout=120).stdout.decode('utf8','ignore')
        if l.endswith(('.md','.txt','.py','.html','.htm','.json','.rtf','.epub')):
            if os.path.getsize(p)>30_000_000: return ''
            if l.endswith('.epub'):
                z=zipfile.ZipFile(p); return ' '.join(html.unescape(re.sub(r'<[^>]+>','',z.read(n).decode('utf8','ignore'))) for n in z.namelist() if n.endswith(('.xhtml','.html','.htm')))
            return open(p,encoding='utf8',errors='ignore').read()
    except Exception as e: return 'ERR '+str(e)
    return None
n=0;errs=[]
for d,ds,fs in os.walk(ROOT):
    rel=d[len(ROOT):]
    if any(s in rel+'/' for s in SKIP): ds[:]=[]; continue
    for f in fs:
        if f.startswith(('~','.')): continue
        p=os.path.join(d,f); t=text(p)
        if t is None: continue
        n+=1
        if t.startswith('ERR '): errs.append((p[len(ROOT):],t)); continue
        t=re.sub(r'\s+',' ',t)
        o=OLD.findall(t); w=NEW.findall(t); r=RAW.findall(t)
        if o or w or r:
            print(f"OLD={len(o)} NEW={len(w)} KJV-RAW={len(r)}  {p[len(ROOT):]}")
            for m in list(OLD.finditer(t))[:40]: print('     OLD:', t[max(0,m.start()-70):m.end()+50])
print('files read',n,'errors',len(errs)); [print('  ERR',e) for e in errs[:20]]
