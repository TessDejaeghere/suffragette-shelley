import json,re,sys
from collections import Counter
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
S=sys.argv[1]; X=sys.argv[2]
exec(open(f'{S}/work/llm_judgments.py').read())
wb=load_workbook(X)
def mk(name,head,rows,widths,dvcol,opts,idx):
    if name in wb.sheetnames: del wb[name]
    s=wb.create_sheet(name,idx); s.append(head)
    for c in s[1]: c.font=Font(bold=True)
    for r in rows: s.append(r)
    dv=DataValidation(type='list',formula1=f'"{opts}"',allow_blank=True); s.add_data_validation(dv); dv.add(f'{dvcol}2:{dvcol}{len(rows)+1}')
    for col,w in zip('ABCDEFGHIJ',widths): s.column_dimensions[col].width=w
    for r in s.iter_rows(min_row=2):
        for c in r: c.alignment=Alignment(wrap_text=True,vertical='top')
    s.freeze_panes='A2'; return s
# --- LLM test sheet
rows=[]; ID2T={}
for k,f,src in [('old',f'{S}/work/vague_cands.json','Vote/CC/Suffragette'),('new',f'{S}/work2/vague_cands.json','Urania/Woman\'s Leader')]:
    for i,c in enumerate(json.load(open(f))):
        lab,span,why=J[k][i]
        t=c['title']; t=t if k=='new' else t
        rows.append([t,c['id'],c['term'],'ja' if c['has_shelley'] else 'nee',lab,span,why,re.sub(r'\s+',' ',c['win']),'',''])
yes=[r for r in rows if not r[4].startswith('geen')]
mk('LLM-test',['Tijdschrift / nummer','Pagina-id','Zoekterm','"Shelley" in venster?','LLM-oordeel','Bewijsfragment (letterlijk)','Uitleg LLM','Venster (±450 tekens)','Beoordeling','Opmerking'],
   rows,[26,26,14,12,22,40,45,90,18,25],'I','LLM juist,LLM fout: wel Shelley,LLM fout: geen Shelley,Twijfel',3)
# --- new journals: layer 1 + mentions
P=json.load(open(f'{S}/work2/passages.json'))
def tierA(p):
    nd=len(set(p['shelley'].split(' / '))); L=len(p['match'])
    return (nd>=2 and p['score']>=85) or (p['score']>=87 and L>=35)
A=[p for p in P if tierA(p)]
cit=[['Citaat',p['journal'],p['identifier'],p['poem'],p['shelley'],p['match'],p['context'],p['score'],'',''] for p in A]
men=[]
for l in open(f'{S}/work2/issues.jsonl'):
    d=json.loads(l); t=d['texts']
    for m in re.finditer(r'Shelley|SHELLEY|Shel-\s*\n\s*ley',t):
        pre=t[max(0,m.start()-25):m.start()]; ctx=re.sub(r'\s+',' ',t[max(0,m.start()-250):m.start()]+'[[ '+m.group(0)+' ]]'+t[m.end():m.end()+250])
        k='Mary Shelley' if re.search(r'Mary|Wollstonecraft',pre) else 'Andere persoon' if re.search(r'(Lady|Mrs\.?|Miss|Mr\.?|GEORGINA|G\.)\s*$',pre) else 'Percy Shelley'
        men.append(['Vermelding ('+k+')',d['journal_names'],d['identifier'],'','','',ctx,'','',''])
mk('Nieuwe tijdschriften',['Soort','Tijdschrift','Pagina-id (LSE)','Gedicht','Tekst Shelley','Gevonden fragment','Context','Gelijkenis','Beoordeling','Opmerking'],
   cit+men,[22,18,30,22,35,35,90,10,18,25],'I','Juist,Fout,Andere bron,Twijfel',4)
u=wb['Uitleg']; n=u.max_row
u.cell(n+2,1,'Nieuwe tijdschriften: Urania en The Woman\'s Leader (blad Nieuwe tijdschriften)').font=Font(bold=True)
u.cell(n+3,1,f"Ongeziene test op 620 pagina's (71 Urania, 549 Woman's Leader) zonder voorselectie en zonder bijstelling van het systeem. Citaten: {len(A)} sterke kandidaten, waarvan 1 echt Shelley-citaat (Ode to the West Wind in Urania); de andere 2 zijn een spreekwoordelijke wending (between the cradle and the grave) en een Bijbelcitaat (O death, where is thy sting) dat Shelley zelf ook gebruikte. Vermeldingen: {len(men)} keer 'Shelley', o.a. Carlyle's oordeel over Shelley in Urania. Les: een filter voor gemeengoed (Bijbel, idioom) is nodig vóór we het hele corpus draaien.").alignment=Alignment(wrap_text=True)
u.cell(n+5,1,'LLM-test voor vagere verwijzingen (blad LLM-test)').font=Font(bold=True)
u.cell(n+6,1,f"{len(rows)} tekstvensters rond woorden die met Shelley geassocieerd zijn (Prometheus, Peterloo, Adonais, skylark, Godwin, Keats, Byron, ...). Het LLM moest per venster oordelen en een letterlijk bewijsfragment geven; elk fragment is automatisch gecontroleerd op letterlijkheid. Oordeel: {len(yes)} vensters met een echte Shelley-verwijzing, {len(rows)-len(yes)} zonder. Opvallend: een lezing over 'Prometheus Unbound' zonder Shelley's naam, een citaat zonder naam (If winter comes...), een verkeerd toegeschreven citaat (slang en adelaar komen uit The Revolt of Islam, niet uit Prometheus Unbound) en een valkuil die werd vermeden (Men of England van Thomas Campbell). Gelieve kolom 'Beoordeling' in te vullen.").alignment=Alignment(wrap_text=True)
wb.save(X); print(len(rows),len(yes),len(A),len(men),Counter(r[0] for r in men))
