# Inject synthetic OCR noise into pages with known (gold) quotations; measure recall of detect.py
import json,random,csv,subprocess,os,sys,shutil
S='shelley'; G=list(csv.DictReader(open(f'{S}/work/gold_pairs.csv')))
gold={(r['identifier'],r['pk']) for r in G}
I=[json.loads(l) for l in open(f'{S}/work/issues.jsonl')]
CONF={'e':'c','c':'e','l':'1','i':'l','n':'u','u':'n','m':'rn','h':'b','o':'0','s':'f','a':'o','t':'f','r':'n'}
def noise(t,cer,rng):
    out=[]
    for ch in t:
        x=rng.random()
        if ch.isalpha() and x<cer:
            k=rng.random()
            if k<0.6: out.append(CONF.get(ch.lower(),ch))           # substitution (confusion)
            elif k<0.75: pass                                         # deletion
            elif k<0.9: out.append(ch+' ')                            # spurious space (split word)
            else: out.append(ch+rng.choice('.,\'’-'))                 # noise char
        else: out.append(ch)
    return ''.join(out)
def pn(s): s=s.lower(); return 'mask' if 'mask' in s else s.replace('the ','').strip()
res=[]
for cer in [0,0.02,0.05,0.08,0.12,0.16,0.20]:
    for seed in [1,2,3]:
        rng=random.Random(seed); d=f'sim_{cer}_{seed}'; os.makedirs(d,exist_ok=True)
        shutil.copy(f'{S}/work/poem_lines.jsonl',d)
        with open(f'{d}/issues.jsonl','w') as f:
            for x in I: x=dict(x); x['texts']=noise(x['texts'],cer,rng); f.write(json.dumps(x)+'\n')
        subprocess.run([sys.executable,'-I','suffragette-shelley/code/detect.py',d,'80'],capture_output=True)
        P=json.load(open(f'{d}/passages.json'))
        def tA(p): return (len(set(p['shelley'].split(' / ')))>=2 and p['score']>=85) or (p['score']>=87 and p['end']-p['start']>=35)
        anyhit={(p['identifier'],pn(p['poem'])) for p in P}
        ahit={(p['identifier'],pn(p['poem'])) for p in P if tA(p)}
        res.append((cer,seed,len(gold&anyhit),len(gold&ahit),len(P)))
        shutil.rmtree(d)
        if cer==0: break
for r in res: print(r)
print('example 5%:', noise('Can man be free if woman be a slave? Thoughts have gone forth whose power can sleep no more.',0.05,random.Random(7)))
print('example 12%:', noise('Can man be free if woman be a slave? Thoughts have gone forth whose power can sleep no more.',0.12,random.Random(7)))
