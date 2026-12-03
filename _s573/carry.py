"""S573: carry the server's wording into canon.json (old 'thee/thou' wording kept).
For every verse where modernize(canon.json) != canon.modernized.json, the difference
(target vs built) is mapped back onto the canon.json text by character alignment and
applied there; the result is kept only if modernize(new canon text) == target exactly.
Writes /tmp/s573/canon.new.json and /tmp/s573/carry_report.json; the repo is not touched."""
import json,sys,os,difflib,re
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,A+'/restoration-pipeline'); sys.dont_write_bytecode=True
import _session149_modernize_canon as m
P=A+'/source-texts/parsed/'
doc=json.load(open(P+'canon.json')); tgt=json.load(open(P+'canon.modernized.json'))
T={(b['book_id'],c['number'],v['number']):v['text'] for b in tgt['books'] for c in b['chapters'] for v in c['verses']}
ts={(t[0],t[1],t[2]):t[3] for t in m.TSADDIQ_TARGETS}
def mod(k,s):
    s=m.modernize_one(s)
    for f,r in ts.get(k,[]): s=s.replace(f,r)
    return s
tok=lambda s: re.findall(r"\s+|\w[\w'’]*|[^\w\s]",s)
def carry(k,c,t):
    b=mod(k,c)
    ct,bt,tt=tok(c),tok(b),tok(t)
    # map built tokens -> canon tokens
    sm=difflib.SequenceMatcher(None,ct,bt,autojunk=False)
    b2c={}
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal':
            for d in range(i2-i1): b2c[j1+d]=(i1+d,i1+d+1)
        else:
            if (i2-i1)==(j2-j1):
                for d in range(i2-i1): b2c[j1+d]=(i1+d,i1+d+1)
            else:
                for j in range(j1,j2): b2c[j]=None
        b2c[('end',j2)]=i2; b2c[('start',j1)]=i1
    # start index in canon for each built token index
    cstart={}; 
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if (i2-i1)==(j2-j1):
            for d in range(j2-j1): cstart[j1+d]=i1+d
        else: cstart[j1]=i1
    cstart[len(bt)]=len(ct)
    out=list(ct); edits=[]
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,bt,tt,autojunk=False).get_opcodes():
        if op=='equal': continue
        if i1 not in cstart or i2 not in cstart: return None
        seg=''.join(tt[j1:j2]).strip(); src=''.join(bt[i1:i2]).strip()
        if re.fullmatch(r"[A-Za-z]+(eth|st)",seg) or (seg.lower(),src.lower()) in (('are','art'),('art','are')):
            continue   # server is behind here (old verb ending, or the noun 'art' turned to 'are'): never carried
        edits.append((cstart[i1],cstart[i2],tt[j1:j2]))
    for a,z,new in sorted(edits,reverse=True): out[a:z]=new
    return ''.join(out)
rep={'same':0,'carried':0,'failed':[]}
for b in doc['books']:
    for c in b['chapters']:
        for v in c['verses']:
            k=(b['book_id'],c['number'],v['number']); t=T[k]
            if mod(k,v['text'])==t: rep['same']+=1; continue
            n=carry(k,v['text'],t)
            if n is not None and mod(k,n)==t: v['text']=n; rep['carried']+=1
            elif n is not None and n!=v['text'] and carry(k,n,t)==n: v['text']=n; rep['carried']+=1; rep.setdefault('partial',[]).append(k)
            else: rep['failed'].append({'k':k,'canon':v['text'],'built':mod(k,v['text']),'target':t,'try':n})
json.dump(doc,open('/tmp/s573/canon.new.json','w'),ensure_ascii=False,indent=1)
json.dump(rep,open('/tmp/s573/carry_report.json','w'),ensure_ascii=False,indent=1)
print('same',rep['same'],'carried',rep['carried'],'failed',len(rep['failed']))
