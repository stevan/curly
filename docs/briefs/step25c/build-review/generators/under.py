import os, sys, subprocess, json, re
from concurrent.futures import ThreadPoolExecutor
HERE=os.environ.get('CURLY_HERE',os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../..')))
OUT=os.environ.get('CURLY_OUT','/tmp/rev25c/out')
HEAD='use v5.42;\nuse experimental "class";\nrole R { method r() { return 1 } }\nclass A { }\nclass B :isa(A) :does(R) { }\nclass C :does(R) { }\nmy Int @ints = (1); my Num @nums = (1.5); my Int %hi = (k => 1); my @plain = (1);\n'
V={
 'Int':['0','-3','9223372036854775807'],
 'Num':['1.5','2','1e300','0+"inf"'],
 'Str':['"x"','""','"12"'],
 'Bool':['true','false','!1','1 == 1'],
 'Maybe[Int]':['undef','4'],
 'Maybe[Num]':['undef','4.5'],
 'Maybe[Str]':['undef','"s"'],
 'ArrayRef':['[1]','\\@ints','\\@plain'],
 'HashRef':['{ k => 1 }','\\%hi'],
 'CodeRef':['sub { 1 }'],
 'ArrayRef[Int]':['\\@ints','[1, 2]'],
 'ArrayRef[Num]':['\\@nums','[1.5]'],
 'HashRef[Int]':['\\%hi','{ k => 2 }'],
 'Maybe[ArrayRef[Int]]':['undef','\\@ints'],
 'Maybe[ArrayRef]':['undef','\\@plain','\\@nums'],
 'A':['A->new','B->new'],
 'B':['B->new'],
 'C':['C->new'],
 'R':['B->new','C->new'],
 'Maybe[A]':['undef','B->new'],
 'Maybe[B]':['undef','B->new'],
 'Maybe[R]':['undef','C->new'],
}
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)
def judge(name, src):
    d=os.path.join(OUT,name); os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'p.pl'),'w').write(src)
    c=run(['node',HERE+'/bin/curlyc.ts','-o',d+'/bin','p.pl'],cwd=d)
    if c.returncode!=0:
        msg=c.stderr.strip()
        return ('COMPILER-INTERNAL' if 'internal error' in msg else 'refused',msg)
    r=run([d+'/bin'],env=dict(os.environ,CURLY_TYPE_CHECK_ALL='1',CURLY_GC_STRESS='1'))
    for x in ('bin','bin.c','bin.rt.o'):
        try: os.remove(os.path.join(d,x))
        except OSError: pass
    out=r.stdout+r.stderr
    if 'internal' in out: return ('INTERNAL',out)
    if r.returncode!=0: return ('fault',out)
    e=run(['node',HERE+'/bin/curlyc.ts','--erase','p.pl'],cwd=d); open(d+'/e.pl','w').write(e.stdout)
    p=run([os.environ['CURLY_PERL_ROLES'],'e.pl'],cwd=d)
    return ('same' if p.stdout==r.stdout and p.returncode==0 else 'WRONG', out+'perl: '+p.stdout+p.stderr)
def one(item):
    mine,decl=item
    name=re.sub(r'\W','_',mine+'-'+decl)
    res=[]
    for form in ('m','f'):
      for n,v in enumerate(V[mine]):
        if form=='m':
            src=HEAD+'class P { method m() returns %s { return %s } }\nclass Q :isa(P) { method m() returns %s { return %s } }\nmy P $o = Q->new;\nmy %s $v = $o->m;\nsay defined $v ? "def" : "undef";\n'%(decl,V[decl][0],mine,v,decl)
        else:
            src=HEAD+'role P { method m returns %s; method go() { my %s $v = $self->m; return defined $v ? "def" : "undef" } }\nclass Q :does(P) { field %s $m :reader = %s; }\nmy P $o = Q->new;\nmy %s $v = $o->m;\nsay defined $v ? "def" : "undef"; say $o->go;\n'%(decl,decl,mine,v,decl)
        k,msg=judge('%s-%s%d'%(name,form,n),src)
        res.append((mine,decl,form+':'+v,k,msg))
        if k=='refused': break
    return res
if __name__=='__main__':
    items=[(m,d) for m in V for d in V]
    with ThreadPoolExecutor(4) as ex, open(OUT+'/../gen3.jsonl','w') as log:
        for res in ex.map(one,items):
            for r in res: log.write(json.dumps(r)+'\n')
            log.flush()
