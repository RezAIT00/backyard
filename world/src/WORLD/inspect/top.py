import json,collections,sys,re
f,n=sys.argv[1],int(sys.argv[2]); N=lambda s: re.sub(r'(_p\d+|_\d+)+$','',s); R=json.load(open(f"C:/Backyard/checks/WORLD/inspect/{f}.json")); g=collections.defaultdict(list); flt=sys.argv[3] if len(sys.argv)>3 else ''
for r in R:
    if flt and not re.search(flt,r['a']+r['b']): continue
    if r.get('near',0)>float(sys.argv[4] if len(sys.argv)>4 else 99): continue
    g[(N(r['a']),r.get('mat',''),N(r['b']),r.get('matb',''))].append(r)
L=sorted(g.items(), key=lambda x:-max(q['score'] for q in x[1])); print(f,len(R),'in groups',len(L))
for k,v in L[:n]:
    r=max(v,key=lambda q:q['score']); print(f"{len(v):4d}x {r['gap']*1000:6.1f}mm n{r['parts']:4d} at {' '.join(f'{x:.2f}' for x in r['at'])} size {' '.join(f'{x:.2f}' for x in r['size'])} {k[0]} [{k[1]}] / {k[2]} [{k[3]}] wall {1000*r.get('wall',0):.1f} near {r.get('near',0):.1f} s {r['score']:.1f}")
