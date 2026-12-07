#!/usr/bin/env python3
import subprocess, os, shutil, re, sys, collections
from concurrent.futures import ThreadPoolExecutor
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))  # the repository
WORK=os.environ.get('S26_WORK','/tmp/step26-work')  # where setup.sh built the workspaces
CC=os.path.join(ROOT,'bin','curlyc.ts')
B=WORK
SPEC={
 ('vector','grey-vector'):[
  ('ops_add concatenates, not adds',          838, r'\$n \+ \$m', '$n . $m'),
  ('ops_mod divides, not mod',                842, r'\$n % \$m', '$n / $m'),
  ('sum multiplies (logic only)',             219, r'ops_add', 'ops_mul'),
  ('client: a fraction as an index',          963, r'\$v->at\(1\)', '$v->at(1.5)'),
  ('client: a numeric string as a value',     989, r'\$v->index_of\(3\)', '$v->index_of("3")'),
  ('client: a number for a Vector',          1078, r'dot_product\(\$v4\)', 'dot_product(5)')],
 ('stream','grey-stream'):[
  ('has_next returns a count',                153, r'\$index < scalar \$array->@\*', 'scalar($array->@*) - $index'),
  ('has_next returns the value (never ends)', 237, r'\$current <= \$end', '$current'),
  ('CORRECT code: old-style 1 for true',      246, r'\{ true \}', '{ 1 }'),
  ('client: a number for a callback',        1050, r'sub \(\$x\) \{ \$x \+ 1 \}', '5'),
  ('client: a word for a count',             1049, r'take\(16\)', 'take("many")')],
 ('executor','grey-executor'):[
  ('is_done returns words',                   196, r'\? 1 : 0', '? "yes" : "no"'),
  ('client: a word for a delay',             2602, r'timeout\(100, \$executor\)', 'timeout("soon", $executor)'),
  ('client: a value for a callback',         2089, r'then\(sub \(\$value\) \{ \$resolved_value = \$value \}\)', 'then(42)'),
  ('client: a word for a duration',          2713, r'delay\(5, 10, \$executor\)', 'delay(5, "ten", $executor)')],
}
def mutate(src, line, rx, rep, who):
    L=src.split('\n'); assert len(re.findall(rx,L[line-1]))==1, (who,line,rx,L[line-1][:90]); L[line-1]=re.sub(rx,lambda m:rep,L[line-1]); return '\n'.join(L)
def run(ws, name, tag, src, exp):
    d=f'{B}/mutants/{ws}_{tag}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/examples'); open(f'{d}/examples/{name}.pl','w').write(src)
    r=subprocess.run(['node',CC,'-o','prog',f'examples/{name}.pl'],cwd=d,capture_output=True,text=True)
    if r.returncode: return 'REFUSED', r.stderr.strip().split('\n')[0].split(': ',1)[-1][:95]
    try: r=subprocess.run(['./prog'],cwd=d,capture_output=True,text=True,timeout=20)
    except subprocess.TimeoutExpired: return 'TIMEOUT','(did not finish in 20s)'
    if r.returncode:
        e=(r.stderr.strip().split('\n') or [''])[-1]
        return ('TYPE-FAULT' if e.startswith('fault: type:') else 'FAULT/DIE'), e[:95]
    return ('SILENT-WRONG' if r.stdout!=exp else 'SILENT-SAME'), ''
jobs=[]
for (ws,name),muts in SPEC.items():
    exp=open(f'{B}/{ws}/orig/{name}.expected').read(); so=open(f'{B}/{ws}/orig/{name}.pl').read(); st=open(f'{B}/{ws}/examples/{name}.pl').read()
    for i,(mn,line,rx,rep) in enumerate(muts):
        jobs.append((ws,name,i,mn,mutate(so,line,rx,rep,'orig'),mutate(st,line,rx,rep,'typed'),exp))
def go(j):
    ws,name,i,mn,so,st,exp=j
    return j[:4], run(f'{ws}{i}',name,'u',so,exp), run(f'{ws}{i}',name,'t',st,exp)
tally=collections.Counter()
with ThreadPoolExecutor(4) as ex: results=list(ex.map(go,jobs))
cur=None
for (ws,name,i,mn),a,b in results:
    if ws!=cur: cur=ws; print(f'\n######## {name}\n{"mutant":42} {"untyped":13} {"typed":13}')
    print(f'{mn:42} {a[0]:13} {b[0]:13}')
    if a[1]: print(f'{"":44}untyped: {a[1]}')
    if b[1]: print(f'{"":44}typed:   {b[1]}')
    tally[(a[0],b[0])]+=1
print('\ntally (untyped -> typed):')
for k,v in sorted(tally.items()): print(f'  {k[0]:13} -> {k[1]:13} x{v}')
