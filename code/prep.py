import pandas as pd, json, re, sys
D=sys.argv[1]; W=sys.argv[2]
a=pd.read_excel(f'{D}/aurelie.xlsx',sheet_name='Resultaten')
iss=(a.drop_duplicates(['identifier','texts']).groupby('identifier')
      .agg(journal_names=('journal_names','first'),title=('title','first'),eventDates=('eventDates','first'),
           texts=('texts',lambda x:'\n\n=====\n\n'.join(x.astype(str)))).reset_index())
print('issues',len(iss), 'truncated(>=32767)', (iss.texts.str.len()>=32767).sum())
print(iss.journal_names.value_counts())
iss.to_json(f'{W}/issues.jsonl',orient='records',lines=True,force_ascii=False)
p=pd.read_excel(f'{D}/poems.xlsx')
rows=[]
for i,r in p.iterrows():
    lines=[l for l in str(r.Poem).split('\n')]
    n=0
    for l in lines:
        t=re.sub(r'\s*_?\d+\s*$','',l).strip()   # strip line numbers like _5
        if not t: continue
        n+=1
        rows.append(dict(poem=str(r.Title).strip(),part=str(r.Part),line_no=n,text=t))
SUPP={'Prometheus Unbound','Hellas','Rosalind, Helen, and Her Child'}
MAP={'Prometheus Unbound':'Prometheus Unbound','Hellas':'Hellas','Rosalind and Helen':'Rosalind, Helen, and Her Child'}
rows=[r for r in rows if r['poem'] not in SUPP]
import os
sp=f'{D}/wikisource_supplement.txt'
if os.path.exists(sp):
    cur=None; cnt={}
    for l in open(sp):
        if l.startswith('#### WORK: '):
            cur=MAP[l[11:].split(' | ')[0].strip()]; continue
        t=re.sub(r'^\s*[A-Z][a-zA-Z]{0,12}\.\s+(?=[A-Z])','',l).strip()   # drop speaker labels like 'Pro. '
        t=re.sub(r'\s*\d+\s*$','',t)
        if len(t)<3 or t.isupper(): continue
        cnt[cur]=cnt.get(cur,0)+1
        rows.append(dict(poem=cur,part='wikisource',line_no=cnt[cur],text=t))
    print('supplement lines',cnt)
pl=pd.DataFrame(rows); print('poem lines',len(pl), pl.poem.nunique())
print(pl.sample(5,random_state=1).to_string())
pl.to_json(f'{W}/poem_lines.jsonl',orient='records',lines=True,force_ascii=False)
