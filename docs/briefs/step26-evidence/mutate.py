import subprocess, os, sys
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))  # the repository
WORK=os.environ.get('S26_WORK','/tmp/step26-work')  # where setup.sh built the workspaces
CC=os.path.join(ROOT,'bin','curlyc.ts')
EX=os.path.join(ROOT,'examples'); HERE=os.path.join(WORK,'procedural')   # the annotated programs setup.sh made; scratch files go there too
def run(src, tag, expected):
    p=f'{HERE}/m_{tag}.pl'; open(p,'w').write(src)
    r=subprocess.run(['node',CC,'-o',f'{HERE}/m_{tag}.bin',p],capture_output=True,text=True)
    if r.returncode!=0: return ('REFUSED', r.stderr.strip().split('\n')[0].split(': ',1)[-1][:110])
    r=subprocess.run([f'{HERE}/m_{tag}.bin'],capture_output=True,text=True,timeout=60)
    if r.returncode!=0:
        e=r.stderr.strip().split('\n')[-1]
        return ('TYPE-FAULT' if 'type:' in e else 'FAULT', e[:110])
    return ('SILENT-WRONG' if r.stdout!=expected else 'SILENT-SAME', '')
M=[ # name, file, old, new, typed_old, typed_new (typed_* default to old/new)
 ('midpoint: forgot the rounding',       'binsearch', 'my $mid = ($lo + $hi - ($lo + $hi) % 2) / 2;', 'my $mid = ($lo + $hi) / 2;', 'my Int $mid = int(($lo + $hi - ($lo + $hi) % 2) / 2);', 'my Int $mid = ($lo + $hi) / 2;'),
 ('heap parent: forgot the rounding',    'pqueue',    'my $p = ($i - 1 - ($i - 1) % 2) / 2;', 'my $p = ($i - 1) / 2;', 'my Int $p = int(($i - 1 - ($i - 1) % 2) / 2);', 'my Int $p = ($i - 1) / 2;'),
 ('pass \\@a where a list is wanted',     'stats',     'printf "mean     %.2f\\n", mean(@heights);', 'printf "mean     %.2f\\n", mean(\\@heights);', None, None),
 ('swapped arguments',                   'inventory', 'restock(gizmo => 5)', 'restock(5 => "gizmo")', None, None),
 ('typo in a record key (write)',        'inventory', '$stock{$_}{qty} -= $items{$_} for', '$stock{$_}{qyt} -= $items{$_} for', None, None),
 ('typo in a record key (read)',         'inventory', 'my $q = $stock{$name}{qty};', 'my $q = $stock{$name}{quantity};', 'my Int $q = $stock{$name}{qty};', 'my Int $q = $stock{$name}{quantity};'),
 ('a word stored where a count goes',    'wordfreq',  '$count{$word}++;', '$count{$word} = $word;', None, None),
 ('lost a factor in lcm',                'gcd',       'return $x / gcd($x, $y) * $y;', 'return $x / gcd($x, $y);', None, None),
 ('not-found is undef, not -1',          'binsearch', 'return -1 if $lo > $hi;', 'return undef if $lo > $hi;', None, None),
 ('string where a quantity goes',        'inventory', '{ widget => 10, manual => 2 },', '{ widget => "ten", manual => 2 },', None, None),
]
print(f'{"mutant":38} {"untyped original":34} typed')
for name,f,o,n,to,tn in M:
    exp=open(f'{EX}/{f}.expected').read()
    so=open(f'{EX}/{f}.pl').read(); st=open(f'{HERE}/{f}.pl').read()
    to=to or o; tn=tn or n
    assert so.count(o)>=1, (name,'orig'); assert st.count(to)>=1, (name,'typed')
    a=run(so.replace(o,n),'u',exp); b=run(st.replace(to,tn),'t',exp)
    print(f'{name:38} {a[0]:14}{"":3}{b[0]:14}')
    if a[1]: print(f'{"":42}untyped: {a[1]}')
    if b[1]: print(f'{"":42}typed:   {b[1]}')
