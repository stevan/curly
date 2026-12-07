#!/usr/bin/env python3
# make.py: writes probes/NAME.pl from the table below, each the helper `mk` and a body.
# A body ends by measuring "f" unless it prints something of its own.
import os, sys
H = '''use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\\n";
    print $fh "hello";
    return $fh;
}
'''
T = '''my $n = -s "f";
say "size $n";
'''
P = {}
def p(name, body, tail=T, head=H): P[name] = head + body.lstrip('\n') + tail
exec(open(os.path.join(os.path.dirname(__file__), 'table.py')).read())
d = os.path.join(os.path.dirname(__file__), 'probes')
for n, s in P.items():
    path = os.path.join(d, n + '.pl')
    if not os.path.exists(path) or open(path).read() != s: open(path, 'w').write(s)
print(len(P), 'probes')
