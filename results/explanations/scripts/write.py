import sys,json,random,time,collections
R='/Users/ojaskothari/code/knights-and-knaves'; sys.path.insert(0,R)
import torch,student
from puzzles import structure
from lessons import write_solution
D='/private/tmp/claude-501/s/949727741187/scratchpad/step1/'
load=lambda n:[json.loads(l) for l in open(f'{R}/data/{n}.jsonl')]
key=lambda r:structure([tuple(s) for s in r['statements']])
used={key(r) for n in('dev','test') for r in load(n)}
rows=[r for r in load('train') if r['n_people']==2 or key(r) not in used]
random.Random(0).shuffle(rows)
picked=[];seen=set()
for n,want in((3,40),(2,10)):
    c=0
    for r in rows:
        if r['n_people']==n and c<want and key(r) not in seen: seen.add(key(r));picked.append(r);c+=1
print(len(rows),'usable',collections.Counter(r['n_people'] for r in picked),collections.Counter(s[0] for r in picked for s in r['statements']),flush=True)
P="Here is a logic puzzle and its full solution. Explain to a beginner why the answer is right, in 2-3 sentences and at most 60 words. Give the key reason, not every case.\n\nPuzzle:\n{}\n\nFull solution:\n{}"
for r in picked: r['solution_text']=write_solution([tuple(s) for s in r['statements']],r['names'])
student.TEMPERATURE=0.9
which=sys.argv[1]; todo=picked if which=='original' else picked[:8]+picked[40:42]
m,t=student.load_student(None if which=='original' else '/Users/ojaskothari/Downloads/final')
torch.manual_seed(0); T=time.time()
with open(D+which+'.jsonl','w') as f:
    for i in range(0,len(todo),4):
        b=todo[i:i+4]
        out=student.answer(m,t,[[{"role":"user","content":P.format(r['puzzle'],r['solution_text'])}] for r in b for _ in range(4)],max_new_tokens=200)
        for j,r in enumerate(b):
            f.write(json.dumps({**{k:r[k] for k in('id','n_people','names','puzzle','solution','solution_text')},'explanations':[a for a,_ in out[4*j:4*j+4]],'finished':[z for _,z in out[4*j:4*j+4]]})+'\n')
        f.flush(); print(i+len(b),len(todo),f'{time.time()-T:.0f}s',flush=True)
