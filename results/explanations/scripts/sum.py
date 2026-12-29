import json,statistics as st,collections
G=collections.defaultdict(dict)
for l in open('grades.jsonl'):
    g=json.loads(l); G[g['model'],g['id']][g['round']]=g
for w in('original','lessons'):
    P=[v for (m,_),v in G.items() if m==w and len(v)==2]
    if not P: continue
    a=[s for v in P for s in v[0]['scores']]; b=[s for v in P for s in v[1]['scores']]
    avg=[[(x+y)/2 for x,y in zip(v[0]['scores'],v[1]['scores'])] for v in P]; f=[x for q in avg for x in q]
    print(w,len(P),'puzzles; mean',round(st.mean(f),2),'hist',sorted(collections.Counter(a+b).items()))
    print(' order swap: corr',round(st.correlation(a,b),2),'mean abs diff',round(st.mean(abs(x-y) for x,y in zip(a,b)),2))
    print(' false step both rounds',sum(x and y for v in P for x,y in zip(v[0]['false'],v[1]['false'])),'either',sum(x or y for v in P for x,y in zip(v[0]['false'],v[1]['false'])),'of',len(a))
    print(' best-worst gap: mean',round(st.mean(max(q)-min(q) for q in avg),2),'gap>=2:',sum(max(q)-min(q)>=2 for q in avg),'best>=7:',sum(max(q)>=7 for q in avg),'best>=6:',sum(max(q)>=6 for q in avg),'all<=3:',sum(max(q)<=3 for q in avg))
    pos=collections.defaultdict(list)
    for v in P:
        for g in v.values():
            for i,x in enumerate(g['order']): pos[i].append(g['scores'][x])
    print(' mean by position',[round(st.mean(pos[i]),2) for i in range(4)])
