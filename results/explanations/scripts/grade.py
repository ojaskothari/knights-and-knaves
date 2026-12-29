import json,os,re,subprocess,tempfile,time,random,threading,sys
from concurrent.futures import ThreadPoolExecutor
CL='/Users/ojaskothari/.vscode/extensions/anthropic.claude-code-2.1.358-darwin-arm64/resources/native-binary/claude'
env={k:v for k,v in os.environ.items() if k not in('ANTHROPIC_API_KEY','ANTHROPIC_AUTH_TOKEN')}
SYS='''You grade explanations of logic puzzles. You see a puzzle, its full correct solution, and four explanations written for a beginner. A good explanation is short and helps a beginner see why the answer is right.

Judge each explanation on:
- Accuracy: every step is true and matches the solution. A false or invalid step is a serious problem.
- Coverage: it includes the key reason the other answers fail.
- Coherence: it is easy to follow on its own.
- Overall quality.

Do not prefer an explanation for being longer. The order of the explanations means nothing. Check each one against the solution before scoring, and score each on its own merits from 1 (useless or wrong) to 10 (excellent). Use the full range.

Reply with only a JSON object: {"notes": [four short strings, the main strength or flaw of each], "has_false_step": [four booleans], "scores": [four integers from 1 to 10]}, all in the order shown.'''
D=os.path.dirname(os.path.abspath(__file__))+'/'
jobs=[]
for w in('original','lessons'):
    for l in (open(D+w+'.jsonl') if os.path.exists(D+w+'.jsonl') else []):
        r=json.loads(l); o=[0,1,2,3]; random.Random(r['id']).shuffle(o)
        jobs+=[(w,r,k,p) for k,p in((0,o),(1,o[::-1]))]
F=D+'grades.jsonl'; done={(g['model'],g['id'],g['round']) for g in map(json.loads,open(F))} if os.path.exists(F) else set()
jobs=[j for j in jobs if (j[0],j[1]['id'],j[2]) not in done]
lock=threading.Lock(); bad=[]; T=time.time()
def go(j):
    w,r,k,o=j
    if len(bad)>=8: return
    msg=f"<puzzle>\n{r['puzzle']}\n</puzzle>\n\n<solution>\n{r['solution_text']}\n</solution>\n\n"+'\n\n'.join(f"<explanation_{i+1}>\n{r['explanations'][x]}\n</explanation_{i+1}>" for i,x in enumerate(o))
    err=''
    for _ in range(2):
        try:
            p=subprocess.run([CL,'-p','--model','claude-haiku-5-5','--effort','medium','--tools','','--strict-mcp-config','--setting-sources','','--no-session-persistence','--system-prompt',SYS,'--output-format','json'],input=msg,capture_output=True,text=True,cwd=tempfile.mkdtemp(),env=env,timeout=180)
            a=json.loads(p.stdout); err=str(a.get('result'))[:300]
            v=json.loads(re.search(r'\{.*\}',a['result'],re.S)[0])
            assert all(len(v[q])==4 for q in('notes','has_false_step','scores')) and all(s in range(1,11) for s in v['scores'])
            back=lambda q:[v[q][o.index(x)] for x in range(4)]
            g=dict(model=w,id=r['id'],round=k,order=o,scores=back('scores'),false=back('has_false_step'),notes=back('notes'),usage=a.get('usage'),models=list(a.get('modelUsage',{})))
            with lock: open(F,'a').write(json.dumps(g)+'\n')
            return
        except Exception as e: err=repr(e)[:200]+err
    bad.append(err)
with ThreadPoolExecutor(8) as ex: list(ex.map(go,jobs))
print(f'{time.time()-T:.0f}s, {len(jobs)} jobs, {len(bad)} errors',bad[:2])
