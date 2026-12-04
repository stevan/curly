import os, sys, subprocess, json, re, random
from concurrent.futures import ThreadPoolExecutor
HERE=os.environ.get('CURLY_HERE',os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../..')))
OUT=os.environ.get('CURLY_OUT','/tmp/rev25c/out')
HEAD='use v5.42;\nuse experimental "class";\n'
TY=[('Int','%d'),('Int','%d'),('Int','%d'),('Num','%d.5'),('Str','"s%d"'),('Maybe[Int]','undef'),('','"n%d"'),('Any','"a%d"'),('Bool','true')]
def member(rng, owner, n, role, must=False):
    t,v=rng.choice(TY); v = v%n if '%' in v else v
    kinds=([] if must else ['none','none','none'])+['method','method','reader','reader2']+(['require','require','require'] if role else [])
    k=rng.choice(kinds)
    ret=('returns '+t) if t else ''
    if k=='none': return ''
    if k=='method': return 'method m() %s { return %s }'%(ret,v)
    if k=='reader': return 'field %s $m :reader = %s;'%(t,v)
    if k=='reader2': return 'field %s $f_%s :reader(m) = %s;'%(t,owner,v)
    if k=='require': return 'method m %s;'%ret
def gen(seed):
    rng=random.Random(seed)
    nr=rng.randint(0,3); nc=rng.randint(1,4)
    out=[]; roles=[]; classes=[]
    for i in range(nr):
        name='R%d'%i
        does=[r for r in roles if rng.random()<0.4]
        out.append('role %s%s { %s method go_%s() { my $v = $self->m; return $v } }'%(name,(' :does(%s)'%', '.join(does)) if does else '',member(rng,name,i,True,True),name))
        roles.append(name)
    for i in range(nc):
        name='C%d'%i
        parent=rng.choice(classes) if classes and rng.random()<0.7 else None
        does=[r for r in roles if rng.random()<0.35]
        attrs=(' :isa(%s)'%parent if parent else '')+((' :does(%s)'%', '.join(does)) if does else '')
        out.append('class %s%s { %s method go_%s() { my $v = $self->m; return $v } }'%(name,attrs,member(rng,name,10+i,False,parent is None),name))
        classes.append(name)
    return '\n'.join(out), roles, classes
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)
def compile_(d, src):
    open(os.path.join(d,'p.pl'),'w').write(src)
    return run(['node',HERE+'/bin/curlyc.ts','-o',d+'/bin','p.pl'],cwd=d)
def one(seed):
    base,roles,classes=gen(seed)
    d=os.path.join(OUT,str(seed)); os.makedirs(d,exist_ok=True)
    c=compile_(d, HEAD+base+'\nsay 1;\n')
    if c.returncode!=0:
        os.remove(d+'/p.pl'); os.rmdir(d)
        return (seed,'COMPILER-INTERNAL' if 'internal error' in c.stderr else 'refused',c.stderr.strip())
    # which (T, C) pairs the compiler lets be written, found by perl: C isa/DOES T
    body=[]; n=0
    probe=HEAD.replace('use v5.42;','use v5.42; no warnings;')
    e=run(['node',HERE+'/bin/curlyc.ts','--erase','p.pl'],cwd=d).stdout
    pairs=[]
    q=e.replace('say 1;','')+''.join('say "%s %s" if %s->new->DOES("%s");\n'%(T,C,C,T) for C in classes for T in roles+classes)
    open(d+'/q.pl','w').write(q)
    pr=run([os.environ['CURLY_PERL_ROLES'],'q.pl'],cwd=d)
    for line in pr.stdout.split('\n'):
        if ' ' in line: pairs.append(line.split())
    has_m=lambda C: True
    stm=[]
    for T,C in pairs:
        n+=1
        stm.append('{ my %s $o = %s->new; my $v = $o->m; say "%s %s ", $v // "undef"; my $w = $o->go_%s; say "go ", $w // "undef"; my Maybe[%s] $mo = $o; my @l = ($mo->m); say scalar(@l); }'%(T,C,T,C,T,T))
    for C in classes:
        stm.append('{ my $v = %s->new->m; say "%s ", $v // "undef"; }'%(C,C))
    src=HEAD+base+'\n'+'\n'.join(stm)+'\n'
    c=compile_(d,src)
    if c.returncode!=0:
        return (seed,'COMPILER-INTERNAL' if 'internal error' in c.stderr else 'refused2',c.stderr.strip())
    r=run([d+'/bin'],env=dict(os.environ,CURLY_TYPE_CHECK_ALL='1',CURLY_GC_STRESS='1'))
    for x in ('bin','bin.c','bin.rt.o'):
        try: os.remove(os.path.join(d,x))
        except OSError: pass
    out=r.stdout+r.stderr
    e=run(['node',HERE+'/bin/curlyc.ts','--erase','p.pl'],cwd=d); open(d+'/e.pl','w').write(e.stdout)
    p=run([os.environ['CURLY_PERL_ROLES'],'e.pl'],cwd=d)
    if 'internal' in out: return (seed,'INTERNAL',out)
    if r.returncode!=0: return (seed,'fault' if p.returncode==0 else 'fault-perl-dies',out[-300:]+'perl:'+p.stderr[-200:])
    return (seed,'same' if p.stdout==r.stdout and p.returncode==0 else 'WRONG', '%d pairs'%len(pairs) if p.stdout==r.stdout else out+'perl: '+p.stdout+p.stderr)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    with ThreadPoolExecutor(4) as ex, open(OUT+'/../gen4.jsonl','a') as log:
        for res in ex.map(one,range(a,b)):
            log.write(json.dumps(res)+'\n'); log.flush()
