#!/usr/bin/env python3
"""Inject plausible bugs into the pristine and the annotated version of a port; compare what catches each.
usage: mutate_cls.py WORKSPACE NAME MUTANTS.py   (WORKSPACE is a name under $S26_WORK)   (MUTANTS.py defines M = [(name, old, new, typed_old, typed_new), ...])"""
import subprocess, os, sys, shutil, re
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))  # the repository
WORK=os.environ.get('S26_WORK','/tmp/step26-work')  # where setup.sh built the workspaces
CC=os.path.join(ROOT,'bin','curlyc.ts')
ws, name, mfile = os.path.join(WORK,sys.argv[1]), sys.argv[2], sys.argv[3]
ns={}; exec(open(mfile).read(), ns); M=ns['M']
exp=open(f'{ws}/orig/{name}.expected').read()
so=open(f'{ws}/orig/{name}.pl').read(); st=open(f'{ws}/examples/{name}.pl').read()
def run(src, tag):
    d=f'{WORK}/mutants/{name}_{tag}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/examples')
    open(f'{d}/examples/{name}.pl','w').write(src)
    r=subprocess.run(['node',CC,'-o','prog',f'examples/{name}.pl'],cwd=d,capture_output=True,text=True)
    if r.returncode: return 'REFUSED', r.stderr.strip().split('\n')[0].split(': ',1)[-1][:100]
    try: r=subprocess.run(['./prog'],cwd=d,capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return 'TIMEOUT',''
    if r.returncode:
        e=(r.stderr.strip().split('\n') or [''])[-1]
        return ('TYPE-FAULT' if e.startswith('fault: type:') else 'FAULT/DIE'), e[:100]
    return ('SILENT-WRONG' if r.stdout!=exp else 'SILENT-SAME'), ''
tally={}
print(f'{"mutant":42} {"untyped":13} {"typed":13}')
for m in M:
    mn,o,n,to,tn=m; to=to or o; tn=tn or n
    assert so.count(o)==1, (mn,'orig count',so.count(o)); assert st.count(to)==1, (mn,'typed count',st.count(to))
    a=run(so.replace(o,n),'u'); b=run(st.replace(to,tn),'t')
    print(f'{mn:42} {a[0]:13} {b[0]:13}')
    if a[1]: print(f'{"":44}untyped: {a[1]}')
    if b[1]: print(f'{"":44}typed:   {b[1]}')
    tally[(a[0],b[0])]=tally.get((a[0],b[0]),0)+1
print('\ntally (untyped -> typed):'); 
for k,v in sorted(tally.items()): print(f'  {k[0]:13} -> {k[1]:13} x{v}')
