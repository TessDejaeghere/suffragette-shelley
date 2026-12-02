import json,re,sys
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
W,X=sys.argv[1],sys.argv[2]
I=[json.loads(l) for l in open(f'{W}/issues.jsonl')]
JN={'011-vote':'The Vote','008-common-cause':'The Common Cause','010-suffragette':'The Suffragette'}
rows=[]
for d in I:
    t=d['texts']
    for m in re.finditer(r'Shelley|SHELLEY|Shel-\s*\n\s*ley',t):
        pre=t[max(0,m.start()-25):m.start()]; ctx=t[max(0,m.start()-250):m.start()]+'[[ '+m.group(0)+' ]]'+t[m.end():m.end()+250]
        if re.search(r'Mary|Wollstonecraft',pre): k='Mary Shelley'
        elif re.search(r'(Lady|Mrs\.?|Miss|Mr\.?|chairman,)\s*$',pre): k='Andere persoon'
        elif re.search(r'Kirkheaton|Grangemoor',ctx): k='Plaatsnaam'
        else: k='Percy Shelley'
        rows.append([JN.get(d['journal_names'],d['journal_names']),d['title'].split('. ',1)[1],d['identifier'],k,ctx.replace('\n',' '),'',''])
rows.sort(key=lambda r:(r[0],r[1]))
wb=load_workbook(X)
if 'Vermeldingen' in wb.sheetnames: del wb['Vermeldingen']
s=wb.create_sheet('Vermeldingen',2)
s.append(['Tijdschrift','Datum','Pagina-id (LSE)','Wie (automatisch)','Context ([[ ]] = vermelding)','Beoordeling','Opmerking'])
for c in s[1]: c.font=Font(bold=True)
for r in rows: s.append(r)
dv=DataValidation(type='list',formula1='"Juist,Fout: andere Shelley,Fout: geen persoon,Twijfel"',allow_blank=True); s.add_data_validation(dv); dv.add(f'F2:F{len(rows)+1}')
for col,w in zip('ABCDEFG',[16,14,26,18,90,20,30]): s.column_dimensions[col].width=w
for r in s.iter_rows(min_row=2):
    for c in r: c.alignment=Alignment(wrap_text=True,vertical='top')
s.freeze_panes='A2'
u=wb['Uitleg']; n=u.max_row
from collections import Counter
c=Counter(r[3] for r in rows)
u.cell(n+2,1,'Vermeldingen van Shelley (blad Vermeldingen)').font=Font(bold=True)
u.cell(n+3,1,f"{len(rows)} keer 'Shelley' op {len({r[2] for r in rows})} pagina's: {c['Percy Shelley']} over Percy Shelley, {c['Mary Shelley']} over Mary Shelley, {c['Andere persoon']} over een andere persoon (Lady/Mrs. Shelley), {c['Plaatsnaam']} plaatsnaam. Eenvoudige regels, nog zonder LLM; enkel op dezelfde voorgeselecteerde pagina's.").alignment=Alignment(wrap_text=True)
wb.save(X); print(len(rows),c)
