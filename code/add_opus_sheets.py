import json,csv,re,sys
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
S,X=sys.argv[1],sys.argv[2]
wb=load_workbook(X)
# 1) add Opus columns to LLM-test (rows are old 0..22 then new 0..21)
s=wb['LLM-test']
op=[json.loads(l) for l in open(f'{S}/work/llm_old.jsonl')]+[json.loads(l) for l in open(f'{S}/work2/llm_new.jsonl')]
s.cell(1,11,'Opus 5.5 oordeel').font=Font(bold=True); s.cell(1,12,'Opus 5.5 bewijs + uitleg').font=Font(bold=True)
for r,a in enumerate(op,start=2):
    s.cell(r,11,a['label']); s.cell(r,12,(a.get('span') or '')+' || '+a.get('why',''))
    for c in (11,12): s.cell(r,c).alignment=Alignment(wrap_text=True,vertical='top')
s.column_dimensions['K'].width=20; s.column_dimensions['L'].width=60
# 2) full-page sheet
G={}
for r in csv.DictReader(open(f'{S}/work/gold_pairs.csv')): G.setdefault(r['identifier'],[]).append(r['pk'])
title={json.loads(l)['identifier']:json.loads(l)['title'] for l in open(f'{S}/work/issues.jsonl')}
rows=[]; npages=0
for f,grp in [(f'{S}/work2/llm_pages_urania.jsonl','Urania (alle 71 pagina\'s)'),(f'{S}/work/llm_pages_sample.jsonl','Vote/CC/Suffragette: 18 pagina\'s met referentie van Aurélie + 20 willekeurige Vote-pagina\'s')]:
    for l in open(f):
        r=json.loads(l); npages+=1
        g=G.get(r['id']); kind='met referentie Aurélie ('+', '.join(g)+')' if g else ('willekeurig' if 'Vote' in grp else '')
        if not r['refs'] and g: rows.append([grp,title.get(r['id'],r['id']),r['id'],kind,'GEMIST','','','','',''])
        for a in r['refs']:
            rows.append([grp,title.get(r['id'],r['id']),r['id'],kind,a['label'],a.get('werk') or '',a['span'],a['why'],'',''])
name='LLM volledige pagina'
if name in wb.sheetnames: del wb[name]
t=wb.create_sheet(name,4)
t.append(['Groep','Nummer','Pagina-id','Soort pagina','Opus 5.5 oordeel','Werk','Bewijsfragment (letterlijk)','Uitleg','Beoordeling','Opmerking'])
for c in t[1]: c.font=Font(bold=True)
for r in rows: t.append(r)
dv=DataValidation(type='list',formula1='"Juist,Fout,Twijfel"',allow_blank=True); t.add_data_validation(dv); dv.add(f'I2:I{len(rows)+1}')
for col,w in zip('ABCDEFGHIJ',[22,24,26,22,18,22,60,60,14,25]): t.column_dimensions[col].width=w
for rr in t.iter_rows(min_row=2):
    for c in rr: c.alignment=Alignment(wrap_text=True,vertical='top')
t.freeze_panes='A2'
u=wb['Uitleg']; n=u.max_row
u.cell(n+2,1,'Update: dezelfde LLM-test met Claude Opus 5.5 via OpenRouter (temperatuur 0)').font=Font(bold=True)
u.cell(n+3,1,"(a) De 45 tekstvensters: Opus 5.5 oordeelt bij alle 45 hetzelfde als de eerste test (wel/geen Shelley); kolommen K-L in blad LLM-test. Het merkte de verkeerde toeschrijving (slang en adelaar) pas op toen het de volledige pagina las. "
 "(b) Volledige pagina's zonder enige voorselectie (blad LLM volledige pagina): op 18 pagina's met een referentie van Aurélie vond het model 17 referenties terug; de gemiste 'To the pure all things are pure' is ook een Bijbelvers (Titus 1:15). Daarnaast vond het extra verwijzingen die Aurélie niet had, o.a. een citaat uit Queen Mab zonder naam ('Necessity, the mother of the world') op een willekeurige Vote-pagina, dat de citaatdetectie alleen als twijfelgeval had. Op de 71 Urania-pagina's: 6 verwijzingen, allemaal juist volgens eerste controle, geen valse treffers (het Bijbelvers en de uitdrukking die de citaatdetectie wel aanduidde, liet het model terecht liggen). "
 "Kost: ongeveer 6,6 dollar voor 109 volledige pagina's en 45 vensters (ca. 6 dollarcent per pagina).").alignment=Alignment(wrap_text=True)
wb.save(X); print(len(rows),npages)
