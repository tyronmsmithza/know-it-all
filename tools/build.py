import json, random, re, sys
from wordfreq import zipf_frequency as zf
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from originals import SA
from kids import KIDS
from kids2 import KIDS2
from ladder import LADDER
from metric import conv, imperial_left

STOP=set('the a an of in on at to for and or is was are were what which who whom whose this that these those how many much did does do by with from as it its his her their be been name called known one first'.split())
def score(q, a, src):
    # Higher = harder. Built from how common the words are in everyday English.
    words=[w for w in re.findall(r"[A-Za-z']+", q.lower()) if w not in STOP and len(w)>2]
    zs=sorted(zf(w,'en') for w in words) or [5]
    rare=sum(zs[:3])/len(zs[:3])                      # rarest words in the question
    if re.search(r"\d", a) or a.lower().strip('. ') in 'one two three four five six seven eight nine ten eleven twelve twenty hundred'.split(): fam=2.4    # numbers and dates are hard to recall
    else: fam=zf(a,'en') or min([zf(w,'en') for w in a.split()]+[0])
    sc=(7-fam)*0.6+(6-rare)*0.6+len(q)/80
    if re.search(r"\b(song|album|recorded|hit|band|group|singer|sang|lyrics?|chart)\b", q, re.I): sc+=1.0
    if re.search(r"\b(US|U\.S\.|American|NFL|MLB|NBA|NHL|MLS|NCAA|Super Bowl|World Series|state of)\b", q): sc+=0.7
    # obscure named things (titles, people, places) make a question hard
    names=re.findall(r"(?<![.?!]\s)(?<!^)\b([A-Z][\w'’-]+(?:\s(?:of|the|and|de|la|von)?\s?[A-Z][\w'’-]+)*)", q)
    if names:
        nz=min(zf(n,'en') for n in names)
        sc+=max(0,3.2-nz)*0.5
    if src in ('television','celebrities','video-games','people'): sc+=1.0
    if re.search(r"\b(episode|character|season|sidekick|fictional|portrayed|played the role|album|single|track|b-side|series)\b", q, re.I): sc+=0.8
    if re.search(r"\b(19|20)\d\d\b", q): sc+=0.3
    if src=='for-kids': sc-=0.8
    return sc

raw = json.load(open('otqa_raw.json'))
MAP = {
 'geo': ['geography'],
 'ent': ['movies', 'television', 'music', 'video-games', 'entertainment'],
 'his': ['history', 'people'],
 'art': ['literature', 'humanities'],
 'sci': ['science-technology', 'animals'],
 'spo': ['sports', 'hobbies'],
 'gen': ['general', 'world', 'for-kids'],
}
CAP = 3000  # per category; only Entertainment and General Knowledge have more than this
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
            q, a, o = conv(fix(x['q'])), conv(fix(x['a'])), [conv(fix(v)) for v in x['o']]
            if any(imperial_left(t) for t in [q, *o]): continue
            if len(o) != 4 or a not in o or len(set(o)) != 4: continue
            if any(BAD_OPT.search(v) for v in o): continue
            if BAD_Q.search(q) or not (14 <= len(q) <= 115): continue
            if re.search(r"^Name (this|the) |pictured|shown (here|below)|this picture|this image|odd (one|game)|sound ?clip|this clip|audio|video clip|listen to|this song clip|screenshot|this photo|this logo", q, re.I): continue
            if max(len(v) for v in o) > 48: continue
            key = q.lower()
            if key in seen: continue
            seen.add(key)
            pool.append([cat, q, a, [v for v in o if v != a], 0, 'o', src, score(q, a, src)])
    # keep the most familiar questions from each source, balanced across sources
    by = {}
    for p in pool: by.setdefault(p[6], []).append(p)
    for v in by.values(): v.sort(key=lambda p: -p[7])   # pop() takes the easiest first
    picked = []
    while len(picked) < CAP and any(by.values()):
        for s in list(by):
            if by[s] and len(picked) < CAP: picked.append(by[s].pop())
    print(cat, len(pool), '->', len(picked))
    out += picked

# difficulty tiers and a starting rating (800 easy .. 1250 hard) from the score
ranked = sorted(out, key=lambda p: p[7])
for i, p in enumerate(ranked):
    f = i / len(ranked)
    p[4] = 1 if f < .4 else 2 if f < .75 else 3
    p.append(round(800 + 450 * f))
out = [p[:6] + [p[8]] for p in out]
for q, a, w, d in SA:
    out.append(['rsa', q, a, w, d, 'k', [0, 850, 1000, 1150][d]])
seen_k = set()
for c, q, a, w, d in KIDS + KIDS2:
    assert c in MAP or c == 'rsa', c
    assert a not in w and len(set(w)) == 3 and q not in seen_k, q
    seen_k.add(q)
    out.append([c, q, a, w, d, 'kid', [0, 850, 950, 1050][d]])
seen_l = set()
for c, q, a, w, lvl in LADDER:
    assert c in MAP or c == 'rsa', c
    assert a not in w and len(set(w)) == 3 and q not in seen_l and 1 <= lvl <= 5, q
    seen_l.add(q)
    out.append([c, q, a, w, lvl, 'lad', [0, 700, 830, 960, 1090, 1220][lvl]])
print('total', len(out))
json.dump(out, open('questions.json', 'w'), ensure_ascii=False, separators=(',', ':'))
