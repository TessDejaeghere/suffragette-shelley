import json,sys,pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
W,OUT=sys.argv[1],sys.argv[2]
P=json.load(open(f'{W}/passages.json')); gold=pd.read_csv(f'{W}/gold_pairs.csv')
JN={'011-vote':'The Vote','008-common-cause':'The Common Cause','010-suffragette':'The Suffragette'}
def row(p):
    date=p['title'].split('. ',1)[1] if '. ' in p['title'] else ''
    ls=sorted(set(p.get('lines',[p['line_no']]))); rg=[]
    for x in ls:
        if rg and x-rg[-1][1]<=1: rg[-1][1]=x
        else: rg.append([x,x])
    lines=', '.join(str(a) if a==b else f'{a}-{b}' for a,b in rg)
    return [JN.get(p['journal'],p['journal']),date,p['identifier'],p['poem'],lines,p['shelley'],p['match'].strip(),p['context'],p['score'],p['end']-p['start'],'','']
H=['Tijdschrift','Datum','Pagina-id (LSE)','Gedicht','Regel(s)','Tekst Shelley','Gevonden fragment','Context ([[ ]] = vondst)','Gelijkenis (0-100)','Lengte (tekens)','Beoordeling','Opmerking']
wb=Workbook(); ws=wb.active; ws.title='Uitleg'
A=sorted([p for p in P if p['tier']=='A'],key=lambda p:(p['journal'],p['title']))
B=sorted([p for p in P if p['tier']=='B' and p['end']-p['start']>=25],key=lambda p:(-p['score'],-(p['end']-p['start'])))[:40]
nf=int((gold.found=='A').sum())
txt=[('Suffragette Shelley: eerste test text reuse',True),('',False),
('Wat: automatische detectie van letterlijke en bijna-letterlijke Shelley-citaten (stap 1 van het nieuwe systeem). Geen LLM; n-gram-zoektocht plus fuzzy alignering, tolerant voor OCR-fouten.',False),
("Corpus: de 499 pagina's uit The Vote, The Common Cause en The Suffragette die in Aurélies analyse zitten.",False),
('Shelley-tekst: 290 gedichten uit shelley_poems.xlsx; Prometheus Unbound, Hellas en Rosalind and Helen aangevuld via Wikisource (waren afgekapt).',False),
('',False),('Resultaten',True),
(f"Zekere vondsten (blad 'Vondsten'): {len(A)}",False),
(f"Recall op Aurélies handmatige referenties: {nf} van {len(gold)} teruggevonden (zie blad 'Vergelijking Aurélie').",False),
('Nieuw t.o.v. Aurélie: Prometheus Unbound III.iv ("And woman, too, frank, beautiful, and kind ..."), The Vote, 17 sept. 1910.',False),
(f"Twijfelgevallen (blad 'Twijfelgevallen'): de {len(B)} hoogst scorende kortere matches. Die zijn grotendeels gewone zinswendingen ('every woman in the land'); ze staan erbij om de grens te laten zien.",False),
('',False),('Vraag aan de beoordelaar',True),
("Vul in de kolom 'Beoordeling' per rij in: Juist citaat / Fout / Andere bron / Twijfel. Opmerkingen mogen vrij.",False),
('',False),('Beperkingen',True),
("De 499 pagina's waren al voorgeselecteerd door de oude 5-gram-zoektocht; de recall op het volledige corpus is dus nog niet gemeten.",False),
('Paginatekst is in de bronbestanden afgekapt op 32.767 tekens (Excel-limiet); daardoor ontbrak één referentie (To the pure all things are pure, Common Cause 20 febr. 1914).',False),
('The Cenci, Oedipus Tyrannus en Charles the First zijn nog onvolledig in het Shelley-bestand.',False)]
for i,(t,b) in enumerate(txt,1):
    c=ws.cell(i,1,t); c.font=Font(bold=b,size=14 if i==1 else 11); c.alignment=Alignment(wrap_text=True,vertical='top')
ws.column_dimensions['A'].width=120
dv_opts='"Juist citaat,Fout,Andere bron,Twijfel"'
def sheet(name,rows):
    s=wb.create_sheet(name); s.append(H)
    for c in s[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='305496'); c.alignment=Alignment(wrap_text=True,vertical='top')
    for r in rows: s.append(r)
    dv=DataValidation(type='list',formula1=dv_opts,allow_blank=True); s.add_data_validation(dv); dv.add(f'K2:K{len(rows)+1}')
    for col,w in zip('ABCDEFGHIJKL',[16,14,26,22,9,45,45,70,11,10,16,30]): s.column_dimensions[col].width=w
    for r in s.iter_rows(min_row=2):
        for c in r: c.alignment=Alignment(wrap_text=True,vertical='top')
    s.freeze_panes='A2'
sheet('Vondsten',[row(p) for p in A]); sheet('Twijfelgevallen',[row(p) for p in B])
s=wb.create_sheet('Vergelijking Aurélie'); s.append(['Pagina','Gedicht','Zoekterm Aurélie','Gevonden door systeem'])
for c in s[1]: c.font=Font(bold=True)
lab={'A':'Ja','B':'Alleen als twijfelgeval','-':'Nee'}
for _,g in gold.iterrows(): s.append([g.title,g.pk,g.q,lab[g.found]])
for col,w in zip('ABCD',[32,22,36,24]): s.column_dimensions[col].width=w
wb.save(OUT); print('saved',OUT,len(A),len(B))
