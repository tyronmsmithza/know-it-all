import json, random, re, sys
sys.path.insert(0, '/home/claude/build')
from originals import SA

raw = json.load(open('/home/claude/build/otqa_raw.json'))
MAP = {
 'geo': ['geography'],
 'ent': ['movies', 'television', 'music', 'video-games', 'entertainment'],
 'his': ['history', 'people'],
 'art': ['literature', 'humanities'],
 'sci': ['science-technology', 'animals'],
 'spo': ['sports', 'hobbies'],
 'gen': ['general', 'world', 'for-kids'],
}
CAP = 650
BAD_OPT = re.compile(r'\b(all|none|both|neither) of (these|the above|them)\b|^(all|none|both|neither)\b|^(true|false|yes|no)$', re.I)
BAD_Q = re.compile(r'\b(current|currently|recent|recently|today|nowadays|as of|latest|this year|last year|so far|lyric|XXX|following|of these|of the above|this one time)\b', re.I)
FIX = {r'\bdont\b': "don't", r'\bdoesnt\b': "doesn't", r'\bdidnt\b': "didn't", r'\bisnt\b': "isn't", r'\bwasnt\b': "wasn't",
       r'\barent\b': "aren't", r'\bwerent\b': "weren't", r'\bcant\b': "can't", r'\bwont\b': "won't", r'\bcouldnt\b': "couldn't",
       r'\bwouldnt\b': "wouldn't", r'\bshouldnt\b': "shouldn't", r'\bIts\b': "It's", r'\bTheyre\b': "They're", r'\bWhos\b': "Who's", r'\bWhats\b': "What's"}

def fix(s):
    s = re.sub(r'\s+', ' ', s).strip()
    for k, v in FIX.items(): s = re.sub(k, v, s)
    return s

random.seed(42)
out, seen = [], set()
for cat, srcs in MAP.items():
    pool = []
    for src in srcs:
        for x in raw[src]:
            q, a, o = fix(x['q']), fix(x['a']), [fix(v) for v in x['o']]
            if len(o) != 4 or a not in o or len(set(o)) != 4: continue
            if any(BAD_OPT.search(v) for v in o): continue
            if BAD_Q.search(q) or not (14 <= len(q) <= 115): continue
            if max(len(v) for v in o) > 48: continue
            key = q.lower()
            if key in seen: continue
            seen.add(key)
            d = 1 if (src == 'for-kids' or len(q) < 52) else (2 if len(q) < 85 else 3)
            pool.append([cat, q, a, [v for v in o if v != a], d, 'o', src])
    # balance across sources
    by = {}
    for p in pool: by.setdefault(p[6], []).append(p)
    for v in by.values(): random.shuffle(v)
    picked = []
    while len(picked) < CAP and any(by.values()):
        for s in list(by):
            if by[s] and len(picked) < CAP: picked.append(by[s].pop())
    print(cat, len(pool), '->', len(picked))
    out += [p[:6] for p in picked]

for q, a, w, d in SA:
    out.append(['rsa', q, a, w, d, 'k'])
print('total', len(out))
json.dump(out, open('/home/claude/build/questions.json', 'w'), ensure_ascii=False, separators=(',', ':'))
