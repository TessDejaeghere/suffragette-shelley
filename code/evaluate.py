import json,pandas as pd,sys
D,W=sys.argv[1],sys.argv[2]
a=pd.read_excel(f'{D}/aurelie.xlsx',sheet_name=None); R=a['Resultaten']; F=a['Referenties']
m=F.merge(R[['Unnamed: 0','identifier','title']],on='Unnamed: 0',how='left')
def pn(s): s=str(s).lower(); return 'mask' if 'mask' in s else s.replace('the ','').strip()
m['pk']=m.title_poem.map(pn)
gold=m.groupby(['identifier','pk']).agg(title=('title','first'),q=('query','first')).reset_index()
P=json.load(open(f'{W}/passages.json'))
def tier(p):
    L=p['end']-p['start']
    if p['nlines']>=2 and p['score']>=85: return 'A'
    if p['score']>=87 and L>=35: return 'A'
    return 'B'
for p in P: p['tier']=tier(p); p['pk']=pn(p['poem'])
best={}
for p in P:
    k=(p['identifier'],p['pk']); best[k]=min(best.get(k,'Z'),p['tier'])
gold['found']=[best.get((i,k),'-') for i,k in zip(gold.identifier,gold.pk)]
print(gold.found.value_counts().to_dict()); print(gold[['title','pk','q','found']].to_string())
gk=set(zip(gold.identifier,gold.pk))
A=[p for p in P if p['tier']=='A']; print('tier A',len(A),'tier B',len(P)-len(A))
print('A not in gold:'); 
for p in A:
    if (p['identifier'],p['pk']) not in gk: print('  ',p['score'],p['nlines'],p['title'],'|',p['poem'],'|',p['shelley'][:60],'||',p['match'][:80])
json.dump(P,open(f'{W}/passages.json','w'),ensure_ascii=False,indent=0); gold.to_csv(f'{W}/gold_pairs.csv',index=False)
