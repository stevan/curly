import itertools, os, sys, subprocess, json, re, hashlib
from concurrent.futures import ThreadPoolExecutor
HERE=os.environ.get('CURLY_HERE',os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../..')))
OUT=os.environ.get('CURLY_OUT','/tmp/rev25c/out')
HEAD='use v5.42;\nuse experimental "class";\n'
GO='method go() { my Int $n = $self->m; say "go ", $n // "undef"; my $f = sub { my Int $k = $self->m; say "clo ", $k // "undef" }; $f->(); }'
OK='method m() returns Int { return 1 }'
D={
 'D1':('A','class A { %s %s }'%(OK,GO)),
 'D2':('A','class A { field Int $m :reader = 1; %s }'%GO),
 'D3':('A','class A0 { %s } class A :isa(A0) { %s }'%(OK,GO)),
 'D4':('A','role RA { %s } class A :does(RA) { %s }'%(OK,GO)),
 'D10':('A','class A { field Int $x :reader(m) = 1; %s }'%GO),
 'D11':('A','role R6 { method m returns Int; } class A :does(R6) { %s %s }'%(OK,GO)),
 'D5':('R','role R { %s %s }'%(OK,GO)),
 'D6':('R','role R { method m returns Int; %s }'%GO),
 'D7':('R','role R0 { method m returns Int; } role R :does(R0) { %s }'%GO),
 'D8':('R','role R0 { %s } role R :does(R0) { %s }'%(OK,GO)),
 'D9':('R','role R { field Int $m :reader = 1; %s }'%GO),
}
# path: (prelude, isa, does-list)
PA={'P1':('', 'A', []), 'P2':('class M :isa(A) { }','M',[]), 'P2b':('class M :isa(A) { %s }'%OK,'M',[])}
PR={'P3':('',None,['R']), 'P4':('class M :does(R) { %s }'%OK,'M',[]), 'P4b':('class M :does(R) { }','M',[]),
    'P5':('role R2 :does(R) { }',None,['R2']), 'P6':('role R2 :does(R) { } class M :does(R2) { %s }'%OK,'M',[]),
    'P7':('class M :does(R) { %s } class M2 :isa(M) { }'%OK,'M2',['R'])}
W={'none':('', '"x"'), 'Str':('Str','"x"'), 'Num':('Num','1.5'), 'MaybeInt':('Maybe[Int]','undef'), 'Int':('Int','2'), 'Bool':('Bool','true'), 'Any':('Any','"x"')}
def gives(w):
    t,v=W[w]; ret=('returns '+t) if t else ''
    ft = t if t!='Any' else 'Any'
    g={
     'G1':('', 'method m() %s { return %s }'%(ret,v), []),
     'G2':('', 'field %s $m :reader = %s;'%(ft,v), []),
     'G3':('', 'field %s $y :reader(m) = %s;'%(ft,v), []),
     'G4':('role X { method m() %s { return %s } }'%(ret,v), '', ['X']),
     'G5':('role X0 { method m() %s { return %s } } role X :does(X0) { }'%(ret,v), '', ['X']),
     'G6':('role X { field %s $m :reader = %s; }'%(ft,v), '', ['X']),
    }
    if w=='none':
        g['G8']=('', 'field $y :writer(m);', [])
        g['G9']=('', 'field @m :reader;', [])
        g['G0']=('', '', [])
    return g
def recvs(T):
    O='OC->new'
    return {
     'var': ('','my %s $o = %s; my Int $n = $o->m; say "var ", $n // "undef";'%(T,O)),
     'maybe': ('','my Maybe[%s] $mo = %s; my Int $n = $mo->m; say "maybe ", $n // "undef";'%(T,O)),
     'elem': ('','my %s @arr = (%s); my Int $n = $arr[0]->m; say "elem ", $n // "undef";'%(T,O)),
     'helem': ('','my %s %%hh = (k => %s); my Int $n = $hh{k}->m; say "helem ", $n // "undef";'%(T,O)),
     'pop': ('','my %s @arr = (%s); my Int $n = (pop @arr)->m; say "pop ", $n // "undef";'%(T,O)),
     'call': ('sub mk() returns %s { return %s }'%(T,O),'my Int $n = mk()->m; say "call ", $n // "undef";'),
     'for': ('','for my %s $it (%s) { my Int $n = $it->m; say "for ", $n // "undef"; }'%(T,O)),
     'tern': ('','my %s $o = %s; my Int $n = (1 ? $o : $o)->m; say "tern ", $n // "undef";'%(T,O)),
     'dor': ('','my Maybe[%s] $mo = %s; my %s $o = %s; my Int $n = ($mo // $o)->m; say "dor ", $n // "undef";'%(T,O,T,O)),
     'self': ('','my $o = %s; $o->go;'%O),
     'aref': ('','my ArrayRef[%s] $ar = [%s]; my Int $n = $ar->[0]->m; say "aref ", $n // "undef";'%(T,O)),
     'param': ('sub take(%s $p) { my Int $q = $p->m; say "par ", $q // "undef"; }'%T,'take(%s);'%O),
     'field': ('class H { field %s $f :param; method run() { my Int $n = $f->m; say "fld ", $n // "undef"; } }'%T,'H->new(f => %s)->run;'%O),
     'arith': ('','my %s $o = %s; my Int $n = $o->m + 0; say "arith ", $n;'%(T,O)),
     'ret': ('sub rr(%s $p) returns Int { return $p->m }'%T,'say "ret ", rr(%s) // "undef";'%O),
    }
def programs():
    for dk,(T,dtext) in D.items():
        paths = PA if T=='A' else PR
        for pk,(ppre,isa,does) in paths.items():
            for w in W:
                for gk,(gpre,gbody,gdoes) in gives(w).items():
                    for sub in (0,1):
                        alld=does+gdoes
                        attrs=(' :isa(%s)'%isa if isa else '')+(' :does(%s)'%', '.join(alld) if alld else '')
                        cls='class O%s { %s }'%(attrs,gbody)
                        oc = 'class OC :isa(O) { }' if sub else 'class OC :isa(O) { method other() { return 0 } }'
                        base='\n'.join(x for x in (dtext,ppre,gpre,cls,oc) if x)
                        yield '%s-%s-%s-%s-%d'%(dk,pk,gk,w,sub), T, base
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)
def judge(name, src):
    d=os.path.join(OUT,name); os.makedirs(d,exist_ok=True)
    f=os.path.join(d,'p.pl'); open(f,'w').write(src)
    c=run(['node',HERE+'/bin/curlyc.ts','-o',d+'/bin','p.pl'],cwd=d)
    if c.returncode!=0:
        msg=c.stderr.strip()
        if 'internal error' in msg: return ('COMPILER-INTERNAL',msg)
        return ('refused',msg)
    env=dict(os.environ,CURLY_TYPE_CHECK_ALL='1',CURLY_GC_STRESS='1')
    r=run([d+'/bin'],env=env)
    for x in ('bin','bin.c','bin.rt.o'):
        try: os.remove(os.path.join(d,x))
        except OSError: pass
    out=r.stdout+r.stderr
    if 'internal' in out: return ('INTERNAL',out)
    if r.returncode!=0: return ('fault',out)
    e=run(['node',HERE+'/bin/curlyc.ts','--erase','p.pl'],cwd=d)
    open(d+'/e.pl','w').write(e.stdout)
    perl=os.environ['CURLY_PERL_ROLES'] if re.search(r'^\s*role ',src,re.M) else os.environ['CURLY_PERL']
    p=run([perl,'e.pl'],cwd=d)
    if p.stdout==r.stdout and p.returncode==0: return ('same',out)
    return ('WRONG', 'perl:\n'+p.stdout+p.stderr+'\ncurly:\n'+out)
def one(item):
    name,T,base=item
    rs=recvs(T)
    allsrc=HEAD+base+'\n'+'\n'.join(v[0] for v in rs.values() if v[0])+'\n'+'\n'.join('{ %s }'%v[1] for v in rs.values())+'\n'
    k,msg=judge(name+'-all',allsrc)
    res=[(name,'all',k,msg)]
    if k not in ('refused','same'):
        for rk,rv in rs.items():
            k2,m2=judge(name+'-'+rk,HEAD+base+'\n'+rv[0]+'\n'+rv[1]+'\n')
            res.append((name,rk,k2,m2))
    return res
if __name__=='__main__':
    items=list(programs())
    if len(sys.argv)>1: items=[i for i in items if re.search(sys.argv[1],i[0])]
    print(len(items),'layouts',file=sys.stderr)
    with ThreadPoolExecutor(4) as ex, open(OUT+'/../'+(sys.argv[2] if len(sys.argv)>2 else 'gen1.jsonl'),'w') as log:
        for res in ex.map(one,items):
            for r in res: log.write(json.dumps(r)+'\n')
            log.flush()
