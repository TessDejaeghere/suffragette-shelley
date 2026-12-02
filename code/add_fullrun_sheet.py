"""Replace the 'LLM volledige pagina' sheet with the full Opus run on all annotated pages (+ Urania)."""
import json,csv,sys
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
S,X=sys.argv[1],sys.argv[2]
R=json.load(open(f'{S}/work/llm_pages_all.json'))
I={json.loads(l)['identifier']:json.loads(l) for l in open(f'{S}/work/issues.jsonl')}
P=json.load(open(f'{S}/work/passages.json'))
G={}
for r in csv.DictReader(open(f'{S}/work/gold_pairs.csv')): G.setdefault(r['identifier'],set()).add(r['pk'])
JN={'011-vote':'The Vote','008-common-cause':'The Common Cause','010-suffragette':'The Suffragette'}
def pn(s): s=(s or '').lower(); return 'mask' if 'mask' in s else s.replace('the ','').split(' (')[0].split(',')[0].strip()
L1={}
for p in P: L1.setdefault((p['identifier'],pn(p['poem'])),set()).add(p.get('tier'))
def l1(i,w):
    t=L1.get((i,pn(w)),set()) if w else set()
    return 'ja (sterk)' if 'A' in t else 'ja (twijfel)' if 'B' in t else 'nee'
rows=[]
for i,r in sorted(R.items(),key=lambda kv:(I[kv[0]]['journal_names'],kv[0])):
    d=I[i]; t=d['title'].split('. ',1)[-1]
    for a in r['refs']:
        w=a.get('werk'); g='ja' if pn(w) in G.get(i,set()) else ''
        rows.append([JN.get(d['journal_names'],d['journal_names']),t,i,a['label'],w or '',a['span'],a['why'],l1(i,w),g,'',''])
for l in open(f'{S}/work2/llm_pages_urania.jsonl'):
    r=json.loads(l)
    for a in r['refs']: rows.append(['Urania','',r['id'],a['label'],a.get('werk') or '',a['span'],a['why'],'','','',''])
wb=load_workbook(X); name='LLM volledige pagina'
if name in wb.sheetnames: del wb[name]
s=wb.create_sheet(name,4)
s.append(['Tijdschrift','Datum','Pagina-id','Opus 5.5 oordeel','Werk','Bewijsfragment (letterlijk)','Uitleg','Ook door citaatdetectie?','Referentie Aurélie?','Beoordeling','Opmerking'])
for c in s[1]: c.font=Font(bold=True)
for r in rows: s.append(r)
dv=DataValidation(type='list',formula1='"Juist,Fout,Twijfel"',allow_blank=True); s.add_data_validation(dv); dv.add(f'J2:J{len(rows)+1}')
for col,w in zip('ABCDEFGHIJK',[16,12,26,18,22,55,60,16,12,14,25]): s.column_dimensions[col].width=w
for rr in s.iter_rows(min_row=2):
    for c in rr: c.alignment=Alignment(wrap_text=True,vertical='top')
s.freeze_panes='A2'
u=wb['Uitleg']; n=u.max_row
u.cell(n+2,1,'Update 2 december: Opus 5.5 op alle 499 geannoteerde pagina\'s (blad LLM volledige pagina)').font=Font(bold=True)
u.cell(n+3,1,"Opus las alle 499 pagina's (252 Vote, 158 Common Cause, 89 Suffragette) volledig, zonder voorselectie; kost ca. 19,6 dollar. Resultaat: 46 verwijzingen op 31 pagina's. Alle 18 sterke vondsten van de citaatdetectie vond het model ook. Daarnaast ongeveer 20 verwijzingen die de citaatdetectie niet heeft, o.a. een citaat uit The Cloud dat door de kolomindeling in stukken in de OCR staat, Matthew Arnolds 'ineffectual angel' als toespeling op Shelley, het romanpersonage Gervase Poore (Hewlett) als verkapte Shelley, en een hele reeks Shelley-lezingen van Charlotte Despard (1910-1917). Kolom 'Ook door citaatdetectie?' toont welke vondsten nieuw zijn.").alignment=Alignment(wrap_text=True)
wb.save(X); print(len(rows))
