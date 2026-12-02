"""Full-page LLM pass (no keyword prefilter): find every reference to P.B. Shelley on a page.
Usage: OPENROUTER_API_KEY=... python3 llm_pages.py issues.jsonl out.jsonl JOURNAL [model]"""
import json, os, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
src, out, journal = sys.argv[1:4]
model = sys.argv[4] if len(sys.argv) > 4 else 'anthropic/claude-opus-5.5'
key = os.environ['OPENROUTER_API_KEY']
SYS = open(os.path.join(os.path.dirname(__file__), 'llm_prompt.txt'), encoding='utf-8').read().replace(
    'lees het tekstvenster', 'lees de volledige OCR-pagina') + """
Er kunnen nul, één of meerdere verwijzingen op de pagina staan. Antwoord enkel met JSON:
{"refs": [{"label": ..., "span": "<letterlijk fragment, max 300 tekens>", "werk": "<Shelley-werk of null>", "why": ...}]}
Geef {"refs": []} als er niets is. Wees streng: alleen wat een Shelley-kenner zou aanwijzen."""
ns = lambda s: re.sub(r'\s+', ' ', s).strip()
def ask(d):
    body = {'model': model, 'temperature': 0, 'messages': [{'role': 'system', 'content': SYS}, {'role': 'user', 'content': d['texts']}]}
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', json.dumps(body).encode(),
                                 {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
    for t in range(6):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300)); break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or t == 5: raise
            time.sleep(10 * 2 ** t)
    txt = r['choices'][0]['message']['content']
    m = re.search(r'\{.*\}', txt, re.S); refs = json.loads(m.group(0))['refs'] if m else []
    for a in refs: a['verbatim'] = ns(a.get('span') or '') in ns(d['texts']) and bool(a.get('span'))
    return {'id': d['identifier'], 'journal': d['journal_names'], 'refs': refs, 'cost': r.get('usage', {}).get('cost', 0)}
def safe(d):
    try: return ask(d)
    except Exception as e: return {'id': d['identifier'], 'journal': d['journal_names'], 'refs': [], 'cost': 0, 'error': repr(e)[:300]}
docs = [json.loads(l) for l in open(src, encoding='utf-8')]
docs = [d for d in docs if d['journal_names'] == journal]
with ThreadPoolExecutor(int(os.environ.get("WORKERS", "4"))) as ex, open(out, 'w', encoding='utf-8') as f:
    for res in ex.map(safe, docs):
        f.write(json.dumps(res, ensure_ascii=False) + '\n'); f.flush()
        print(res['id'], len(res['refs']), round(res['cost'] or 0, 3))
