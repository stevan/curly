# kind: refused
# perl does not compile it: syntax error near "{{ " (T736).
use v5.42;
my $x = 'k';
my $r = { 1 => 'v' };
say $r->{{ $x => 1 }->{k}};
