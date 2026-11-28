#!/usr/bin/env python3
"""The independent review of step 17a: programs by hand, one a line of
stdin (hand.txt has those the findings were narrowed with), each under
perl 5.42 and the compiler, in the working directory: SAME, or DIFF with
what each did.

    cd build && python3 ../docs/briefs/step17a-review/reader/quick.py < ../docs/briefs/step17a-review/reader/hand.txt"""
import subprocess,sys,os
P=os.environ.get('CURLY_PERL','/opt/perl-5.42/bin/perl')
W=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..'))
pre="use v5.42; use experimental 'class';\nsub show($n, @r) { say \"$n: \", scalar(@r), \" \", join(\",\", map { !defined($_) ? \"u\" : ref($_) ? \"REF\" : \"[$_]\" } @r) }\n"
bodies=sys.stdin.read().strip().split('\n')
for b in bodies:
    src=pre+b+'\n'; open('t.pl','w').write(src)
    p=subprocess.run([P,'t.pl'],capture_output=True,text=True)
    c=subprocess.run(['node',W+'/bin/curlyc.ts','-o','t.bin','t.pl'],capture_output=True,text=True)
    if c.returncode: o='REFUSED '+c.stderr.strip().split('t.pl:')[-1][:150]
    else:
        r=subprocess.run(['./t.bin'],capture_output=True,text=True); o=(r.stdout+r.stderr).strip().replace('\n',' / ')[:200]
    po=(p.stdout+p.stderr).strip().replace('\n',' / ')[:200]
    print(('SAME ' if po==o else 'DIFF ')+b[:150]); print('   perl:',po); 
    if po!=o: print('   ours:',o)
