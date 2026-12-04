import os, sys, subprocess, json, re
from concurrent.futures import ThreadPoolExecutor
HERE=os.environ.get('CURLY_HERE',os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../..')))
OUT=os.environ.get('CURLY_OUT','/tmp/rev25c/out')
HEAD='use v5.42;\nuse experimental "class";\n'
def show(v, kind):
    if kind=='i': return '(%s // "u")'%v
    if kind=='a': return '"[" . join(",", @%s) . "]"'%v
    if kind=='l': return '"(" . join(",", %s) . ")"'%v
    if kind=='pa': return '(push(@%s, 1.5), "[" . join(",", @%s) . "]")[1]'%(v,v)
# name: (signature or None for bare, [show exprs])
P={
 'int':('(Int $x)',[show('$x','i')]),
 'aint':('(ArrayRef[Int] $ys)',[show('$ys','a')]),
 'x_aint':('($x, ArrayRef[Int] $ys)',[show('$x','i'),show('$ys','a')]),
 'int_aint':('(Int $x, ArrayRef[Int] $ys)',[show('$x','i'),show('$ys','a')]),
 'intdef':('(Int $x = 3)',[show('$x','i')]),
 'intdor':('(Int $x //= 3)',[show('$x','i')]),
 'mint':('(Maybe[Int] $x)',[show('$x','i')]),
 'free':('($x)',[show('$x','i')]),
 'slurpy':('(@r)',[show('@r','l')]),
 'none':('()',[]),
 'href':('(HashRef[Int] $h)',['join(",", sort keys %$h)']),
}
Q=dict(P)
Q.update({
 'bare':(None,[]),
 'nameless':('($)',[]),
 'int_slurpy':('(Int $x, @r)',[show('$x','i'),show('@r','l')]),
 'int_more':('(Int $x, Str $t = "t")',[show('$x','i'),show('$t','i')]),
 'num':('(Num $x)',[show('$x','i')]),
 'anum':('(ArrayRef[Num] $ys)',[show('$ys','a')]),
 'aref':('(ArrayRef $ys)',[show('$ys','a')]),
 'afree':('($ys)',['(push(@$ys, "s"), "[" . join(",", @$ys) . "]")[1]']),
 'x_anum':('($x, ArrayRef[Num] $ys)',[show('$x','i'),show('$ys','a')]),
 'x_afree':('($x, $ys)',[show('$x','i'),'(push(@$ys, "s"), "[" . join(",", @$ys) . "]")[1]']),
 'int_aint_def':('(Int $x, ArrayRef[Int] $ys = [9])',[show('$x','i'),show('$ys','a')]),
 'intdor2':('(Int $x //= 4)',[show('$x','i')]),
 'intor':('(Int $x ||= 4)',[show('$x','i')]),
 'maint':('(Maybe[ArrayRef[Int]] $ys)',['defined $ys ? "[" . join(",", @$ys) . "]" : "u"']),
})
ARGS=['', '1', '[1, 2]', '1, [1, 2]', 'undef', '"s"', '1.5', '{ k => 1 }', '1, 2']
def meth(cls, sig, shows):
    body='return join(" ", "%s"%s);'%(cls, ''.join(', '+s for s in shows))
    return 'method k%s { %s }'%(sig if sig is not None else '', body)
def programs():
    for pk,(ps,pshow) in P.items():
        for qk,(qs,qshow) in Q.items():
            for form in ('isa','role','self','new'):
                if form in ('role','self') and pk!=qk and qk not in ('int_more','int_slurpy','free','intdor2','anum','aref','int_aint_def'): continue
                if form=='isa': base='class A { %s }\nclass B :isa(A) { %s }\n'%(meth('A',ps,pshow),meth('B',qs,qshow)); recv='my A $o = B->new;'; call='$o->k(%s)'
                elif form=='role': base='role A { %s }\nclass B :does(A) { %s }\n'%(meth('A',ps,pshow),meth('B',qs,qshow)); recv='my A $o = B->new;'; call='$o->k(%s)'
                elif form=='self': base='class A { %s method go%%d() { return $self->k(%%s) } }\nclass B :isa(A) { %s }\n'%(meth('A',ps,pshow).replace('%','%%'),meth('B',qs,qshow).replace('%','%%')); recv='my $o = B->new;'; call=None
                else:
                    if pk!=qk: continue
                    base='class B { %s }\n'%meth('B',qs,qshow); recv=''; call='B->new->k(%s)'
                yield '%s-%s-%s'%(pk,qk,form), base, recv, call
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)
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
    e=run(['node',HERE+'/bin/curlyc.ts','--erase','p.pl'],cwd=d)
    open(d+'/e.pl','w').write(e.stdout)
    perl=os.environ['CURLY_PERL_ROLES'] if re.search(r'^\s*role ',src,re.M) else os.environ['CURLY_PERL']
    p=run([perl,'e.pl'],cwd=d)
    pinfo='perl[%d]: %s%s'%(p.returncode,p.stdout,p.stderr)
    if 'internal' in out: return ('INTERNAL',out)
    if r.returncode!=0: return ('fault' if p.returncode==0 else 'fault-perl-dies',out+pinfo)
    if p.stdout==r.stdout and p.returncode==0: return ('same',out)
    return ('WRONG', pinfo+'\ncurly:\n'+out)
def one(item):
    name,base,recv,call=item
    res=[]
    # the classes alone first
    if call is None:
        src0=HEAD+(base%(0,'1'))+'say 1;\n'
    else: src0=HEAD+base+'say 1;\n'
    k,msg=judge(name+'-cls',src0)
    if k=='refused': return [(name,'cls',k,msg)]
    for n,a in enumerate(ARGS):
        if call is None: src=HEAD+(base%(n,a))+recv+'\nsay $o->go%d;\n'%n
        else: src=HEAD+base+recv+'\nsay '+(call%a)+';\n'
        k,msg=judge('%s-%d'%(name,n),src)
        res.append((name,a,k,msg))
    return res
if __name__=='__main__':
    items=list(programs())
    if len(sys.argv)>1: items=[i for i in items if re.search(sys.argv[1],i[0])]
    print(len(items),'layouts',file=sys.stderr)
    with ThreadPoolExecutor(4) as ex, open(OUT+'/../'+(sys.argv[2] if len(sys.argv)>2 else 'gen2.jsonl'),'w') as log:
        for res in ex.map(one,items):
            for r in res: log.write(json.dumps(r)+'\n')
            log.flush()
