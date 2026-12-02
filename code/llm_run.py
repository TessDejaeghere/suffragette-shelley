"""LLM judge for vague Shelley references via OpenRouter (OpenAI-compatible API).
Usage: OPENROUTER_API_KEY=... python3 llm_run.py vague_cands.json out.jsonl [model]
Each window -> JSON {label, span, why}; span is checked to occur verbatim in the window."""
import json, os, re, sys, time, urllib.request, urllib.error
cands, out = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else 'anthropic/claude-opus-5.5'
prompt = open(os.path.join(os.path.dirname(__file__), 'llm_prompt.txt'), encoding='utf-8').read()
key = os.environ['OPENROUTER_API_KEY']
ns = lambda s: re.sub(r'\s+', ' ', s).strip()
def ask(win):
    body = {'model': model, 'temperature': 0, 'messages': [{'role': 'system', 'content': prompt + '\nAntwoord enkel met JSON: {"label": ..., "span": ..., "why": ...}'},
                         {'role': 'user', 'content': win}]}
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', json.dumps(body).encode(),
                                 {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
    for t in range(6):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=180)); break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or t == 5: raise
            print('retry', e.code, e.read()[:200]); time.sleep(10 * 2 ** t)
    txt = r['choices'][0]['message']['content']
    m = re.search(r'\{.*\}', txt, re.S)
    a = json.loads(m.group(0)); a['usage'] = r.get('usage', {}); return a
with open(out, 'w', encoding='utf-8') as f:
    for i, c in enumerate(json.load(open(cands, encoding='utf-8'))):
        a = ask(c['win'])
        a['verbatim'] = (not a.get('span')) or ns(a['span']) in ns(c['win'])
        if not a['verbatim']: a['label'] = 'geen (bewijs niet letterlijk)'
        f.write(json.dumps({'i': i, 'id': c['id'], 'term': c['term'], 'model': model, **a}, ensure_ascii=False) + '\n')
        print(i, a.get('label'))
