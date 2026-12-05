#!/usr/bin/env python3
"""Exact census of a file's annotations: the characters `curlyc --erase` blanks ARE the annotations.
usage: analyze.py ANNOTATED.pl [ORIG.pl] -- prints counts; with ORIG, also checks line count and that
erase(annotated) differs from orig only in non-annotation ways (it should be identical)."""
import subprocess, sys, re, collections
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))  # the repository
WORK=os.environ.get('S26_WORK','/tmp/step26-work')  # where setup.sh built the workspaces
CC=os.path.join(ROOT,'bin','curlyc.ts')
def segments(path):
    a=open(path).read().split('\n')
    import tempfile
    with tempfile.NamedTemporaryFile('w+',suffix='.pl') as tf:  # a FILE, not a pipe: curlyc --erase truncates a pipe at 64 KiB
        e=subprocess.run(['node',CC,'--erase',path],stdout=tf,stderr=subprocess.PIPE,text=True)
        if e.returncode: sys.exit('erase failed: '+e.stderr[:300])
        tf.seek(0); out=tf.read()
    b=out.split('\n'); assert len(a)==len(b),(len(a),len(b))
    segs=[]
    for n,(la,lb) in enumerate(zip(a,b),1):
        i=0; runs=[]
        while i<len(la):
            if la[i]!=lb[i]:
                j=i
                while j<len(la) and la[j]!=lb[j]: j+=1
                runs.append([i,j]); i=j
            else: i+=1
        merged=[]
        for r in runs:
            if merged and la[merged[-1][1]:r[0]].strip()=='' : merged[-1][1]=r[1]
            else: merged.append(r)
        for s,t in merged: segs.append((n,la[s:t],la))
    return segs,a,b
WEAK={'Any','HashRef','ArrayRef','CodeRef'}
def kind(s):
    if s.startswith('returns'): return ('returns', s[7:].strip())
    return ('decl', s)
def precise(t):
    t=t.strip()
    return t not in WEAK and t!='Maybe[Any]'
if __name__=='__main__':
    path=sys.argv[1]; segs,a,b=segments(path)
    # only library code: stop at the test marker
    cut=len(a)
    for i,l in enumerate(a,1):
        if re.match(r'#\s*----\s*(the\s+)?[Tt]est',l): cut=i; break
    lib=[s for s in segs if s[0]<cut]; tst=[s for s in segs if s[0]>=cut]
    c=collections.Counter()
    for n,s,l in lib:
        k,t=kind(s)
        c[k]+=1
        c['precise' if precise(t) else 'weak']+=1
        if k=='decl' and re.match(r'\s*field\b',l): c['field-typed']+=1
    meth=sum(1 for l in a[:cut-1] if re.match(r'\s*method\s+\w',l))
    subs=sum(1 for l in a[:cut-1] if re.match(r'\s*sub\s+\w',l))
    flds=sum(1 for l in a[:cut-1] if re.match(r'\s*field\b',l))
    mret=sum(1 for l in a[:cut-1] if re.match(r'\s*(method|sub)\s+\w',l) and any(s[0]==a.index(l)+1 and s[1].startswith('returns') for s in lib)) if False else None
    # methods/subs with a returns: a returns segment on the same logical line as a method/sub keyword (library)
    lines_with_ret={s[0] for s in lib if s[1].startswith('returns')}
    defs=[i for i,l in enumerate(a[:cut-1],1) if re.match(r'\s*(method|sub)\s+\w',l)]
    def has_ret(i):  # a returns on the def's own line; or on later lines only while the body has not opened
        j=i
        while True:
            if j in lines_with_ret: return True
            if '{' in a[j-1] or j>=i+3: return False   # body opened on this line: no returns after it belongs to this def
            j+=1
    ret_defs=sum(1 for i in defs if has_ret(i))
    print(f'{path}: library lines 1-{cut-1}; test section annotations: {len(tst)}')
    print(f'  annotation sites in library: {len(lib)}  (precise {c["precise"]}, weak/vacuous {c["weak"]})')
    print(f'  methods+subs: {len(defs)}, with returns: {ret_defs}   fields: {flds}, typed fields: {c["field-typed"]}')
    t=collections.Counter(re.sub(r'\[.*','[..]' if '[' in s else '',s).strip() for n,s,l in lib if not s.startswith('returns'))
    print('  declared types:', ', '.join(f'{k or "?"}:{v}' for k,v in t.most_common(14)))
    if len(sys.argv)>2:
        o=open(sys.argv[2]).read().split('\n')
        print('  line count same as orig:', len(o)==len(a), f'({len(a)} vs {len(o)})')
        import re as _r; print('  erase(annotated) == orig (whitespace-insensitive):', _r.sub(r'\s+','','\n'.join(b))==_r.sub(r'\s+','',open(sys.argv[2]).read()))
