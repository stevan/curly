# kind: fault
# length of undef is undef (T948).
use v5.42;
my %h = (k => "abc");
my $n = length($h{k});
say $n;
my $any = length($h{zz});
my Int $u = $any;
say "after";
