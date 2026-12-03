"""S573: run the S149 modernizer on canon.json (or argv[1]) in memory and
compare, verse by verse, with canon.modernized.json. Writes nothing into the repo."""
import json,sys,copy,collections,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,A+'/restoration-pipeline')
sys.dont_write_bytecode=True
import _session149_modernize_canon as m
src=sys.argv[1] if len(sys.argv)>1 else A+'/source-texts/parsed/canon.json'
doc=json.load(open(src)); tgt=json.load(open(A+'/source-texts/parsed/canon.modernized.json'))
for b in doc['books']:
    for c in b['chapters']:
        for v in c['verses']:
            v['text']=m.modernize_one(v['text'])
m.apply_tsaddiq_targets({b['book_id']:b for b in doc['books']},[])
def flat(d): return {(b['book_id'],c['number'],v['number']):v['text'] for b in d['books'] for c in b['chapters'] for v in c['verses']}
fa,fb=flat(doc),flat(tgt)
print('verses built',len(fa),'target',len(fb),'only built',len(set(fa)-set(fb)),'only target',len(set(fb)-set(fa)))
diff=[k for k in fb if fa.get(k)!=fb[k]]
print('differ',len(diff))
print(dict(collections.Counter(k[0] for k in diff)))
json.dump([{'k':k,'built':fa.get(k),'target':fb[k]} for k in diff],open('/tmp/s573/diff.json','w'),ensure_ascii=False,indent=1)
def strip(d):
    d=copy.deepcopy(d)
    for b in d['books']:
        for c in b['chapters']:
            for v in c['verses']: v['text']=''
    return d
print('non-text equal:',strip(doc)==strip(tgt))
