"""Layer 1: near-literal text reuse of Shelley lines in OCR'd periodicals.
word 3-gram seeding -> per-line candidate windows -> fuzzy local alignment (rapidfuzz)."""
import json, re, sys, unicodedata
from collections import defaultdict, Counter
from rapidfuzz import fuzz
W=sys.argv[1]; MIN_SCORE=float(sys.argv[2]) if len(sys.argv)>2 else 80
STOP=set("the a an and or of to in on at by for with from as is was be are were it its this that these those his her their our your my thy thee thou i we you he she they them him me us not no but so if then than all".split())
def norm_tok(s):
    # NFKD: ligatures (ﬁ -> fi) and long s (ſ -> s) become plain letters, and accented
    # letters split into letter + accent mark; dropping the marks keeps naïve -> naive
    s=unicodedata.normalize('NFKD',s).lower()
    s=''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z]","",s)
def tokens(text):
    # join hyphenated line breaks, keep char offsets in ORIGINAL text
    out=[]
    for m in re.finditer(r"[A-Za-zÀ-ÿſ'’]+(?:-\s*\n\s*[A-Za-zÀ-ÿſ'’]+)?",text):
        t=norm_tok(m.group(0))
        if t: out.append((t,m.start(),m.end()))
    return out
lines=[json.loads(l) for l in open(f'{W}/poem_lines.jsonl')]
# index 3-grams of lines with >=4 content-ish words
idx=defaultdict(set); ltoks=[]
for li,L in enumerate(lines):
    tk=[t for t,_,_ in tokens(L['text'])]; ltoks.append(tk)
    if len(tk)<4: continue
    for g in zip(tk,tk[1:],tk[2:]):
        if sum(w not in STOP for w in g)>=1: idx[g].add(li)
issues=[json.loads(l) for l in open(f'{W}/issues.jsonl')]
# document frequency of 3-grams in corpus -> drop very common ones (boilerplate / idiom)
df=Counter()
itoks=[]
for d in issues:
    tk=tokens(d['texts']); itoks.append(tk)
    df.update(set(zip([t for t,_,_ in tk],[t for t,_,_ in tk][1:],[t for t,_,_ in tk][2:])))
N=len(issues); common={g for g,c in df.items() if c>0.05*N}
hits=[]
for d,tk in zip(issues,itoks):
    words=[t for t,_,_ in tk]
    seeds=defaultdict(list)
    for i,g in enumerate(zip(words,words[1:],words[2:])):
        if g in idx and g not in common:
            for li in idx[g]: seeds[li].append(i)
    for li,pos in seeds.items():
        need=2 if len(ltoks[li])>=7 else 1
        if len(set(pos))<need: continue
        n=len(ltoks[li])
        a=max(0,min(pos)-3); b=min(len(tk)-1,max(pos)+n+3)
        s0,e0=tk[a][1],tk[b][2]
        window=d['texts'][s0:e0]
        al=fuzz.partial_ratio_alignment(lines[li]['text'].lower(),window.lower())
        if al is None or al.score<MIN_SCORE: continue
        ss,ee=s0+al.dest_start,s0+al.dest_end
        if ee-ss<20: continue
        hits.append(dict(journal=d['journal_names'],identifier=d['identifier'],title=d['title'],year=d['eventDates'],
            poem=lines[li]['poem'],part=lines[li]['part'],line_no=lines[li]['line_no'],li=li,
            shelley=lines[li]['text'],start=ss,end=ee,match=d['texts'][ss:ee].replace('\n',' '),score=round(al.score,1)))
# merge consecutive lines of same poem in same issue into passages
hits.sort(key=lambda h:(h['identifier'],h['poem'],h['start']))
pas=[]
for h in hits:
    p=pas[-1] if pas else None
    if p and p['identifier']==h['identifier'] and p['poem']==h['poem'] and h['start']-p['end']<300:
        p['line_to']=max(p['line_to'],h['line_no']); p['lines'].append(h['line_no']); p['shelley']+=' / '+h['shelley']; p['end']=max(p['end'],h['end']); p['start']=min(p['start'],h['start'])
        p['scores'].append(h['score']); p['nlines']+=1
    else:
        q=dict(h); q['line_to']=h['line_no']; q['lines']=[h['line_no']]; q['scores']=[h['score']]; q['nlines']=1; pas.append(q)
docs={d['identifier']:d['texts'] for d in issues}
for p in pas:
    t=docs[p['identifier']]; p['match']=t[p['start']:p['end']].replace('\n',' ')
    p['context']=(t[max(0,p['start']-200):p['start']]+' [[ '+t[p['start']:p['end']]+' ]] '+t[p['end']:p['end']+200]).replace('\n',' ')
    p['score']=round(sum(p['scores'])/len(p['scores']),1); del p['scores']
json.dump(pas,open(f'{W}/passages.json','w'),ensure_ascii=False,indent=0)
print('line hits',len(hits),'passages',len(pas))
c=Counter(p['poem'] for p in pas); print(c.most_common(15))
