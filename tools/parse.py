import os,re,json,sys,random
root=sys.argv[1]; out={}
for cat in sorted(os.listdir(root)):
    txt=open(os.path.join(root,cat),encoding='utf-8',errors='replace').read()
    qs=[]
    for blk in re.split(r'\n\s*\n',txt):
        lines=[l.strip() for l in blk.strip().split('\n') if l.strip()]
        if not lines or not lines[0].startswith('#Q'): continue
        q=lines[0][2:].strip(); ans=None; opts=[]
        extra=[]
        for l in lines[1:]:
            if l.startswith('^'): ans=l[1:].strip()
            elif re.match(r'^[A-H] ',l): opts.append(l[2:].strip())
            elif not opts and ans is None: q+=' '+l
        if ans and len(opts)>=2: qs.append(dict(q=q,a=ans,o=opts))
    out[cat]=qs
json.dump(out,open('/home/claude/build/otqa_raw.json','w'))
for c,v in out.items(): print(c,len(v))
