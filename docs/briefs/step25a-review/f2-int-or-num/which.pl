# GAP (documentation): which whole-valued numbers are an Int is the
# runtime's tag, and "+ 0" changes it for some and not others. Each line
# is tried alone (argument 1 to 8); perl prints the same number for all.
use v5.42;
my $k = shift(@ARGV) // 1;
if ($k == 1) { my Int $n = 10 / 2;      say $n; }   # faults: a Num
if ($k == 2) { my Int $n = 10 / 2 + 0;  say $n; }   # 5
if ($k == 3) { my Int $n = 5.0;         say $n; }   # faults: a Num
if ($k == 4) { my Int $n = 5.0 + 0;     say $n; }   # 5
if ($k == 5) { my Int $n = "5.0" + 0;   say $n; }   # faults: a Num
if ($k == 6) { my Int $n = "5e0" + 0;   say $n; }   # 5
if ($k == 7) { my Int $n = 2.5 + 2.5;   say $n; }   # faults: a Num
if ($k == 8) { my Int $n = -(10 / 2);   say $n; }   # faults: a Num
