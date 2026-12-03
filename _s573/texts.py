"""S573: three verse-by-verse comparisons against the server's text (the packed copy
app/public/offline/canon/*.json, written by `npm run pack:canon`).
  python3 _s573/texts.py            -> numbers; details in /tmp/s573/texts_report.json"""
import json,os,sys,re,glob,collections
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srv={}
for p in glob.glob(A+'/app/public/offline/canon/*.json'):
    d=json.load(open(p)); slug=d['chapters']['book']['slug']
    for chn,det in d['detail'].items():
        for v in det['verses']:
            srv[(slug,int(chn),v.get('verse_number',v.get('number')))]=v['text']
print('server (packed) verses:',len(srv))
fl=lambda p:{(b['book_id'],c['number'],v['number']):v['text'] for b in json.load(open(p))['books'] for c in b['chapters'] for v in c['verses']}
rep={}
def cmpd(name,other):
    both=[k for k in srv if k in other]; diff=[k for k in both if srv[k]!=other[k]]
    ch=sorted({(k[0],k[1]) for k in diff})
    print('%-28s verses %d  in both %d  missing %d  differ %d verses in %d chapters'%(name,len(other),len(both),len(srv)-len(both),len(diff),len(ch)))
    rep[name]=[{'k':k,'server':srv[k],'file':other[k]} for k in diff]
cmpd('canon.modernized.json',fl(A+'/source-texts/parsed/canon.modernized.json'))
for name,p in (('audio-text/canon_live.json',A+'/audio-text/canon_live.json'),('tts/chapters_all.json',A+'/tts/chapters_all.json')):
    d=json.load(open(p)); o={}
    for c in d:
        for v in c['verses']:
            o[(c['book'],c['chapter'],v['n'])]=v['raw']   # 'raw' is the shown text; 'text' is the spoken form
    cmpd(name,o)
json.dump(rep,open('/tmp/s573/texts_report.json','w'),ensure_ascii=False,indent=1)
