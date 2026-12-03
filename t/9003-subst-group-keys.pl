# D364: in a replacement a group is a key or an index, as a scalar variable is.
use v5.42;
my %h = (a => "A", b => "B");
my $s = "a b";
$s =~ s/(\w)/$h{$1}/g;
say $s;
my @a = qw(z o t);
my $t = "1 2 0";
$t =~ s/(\d)/$a[$1]/g;
say $t;
my $u = "a b";
$u =~ s/\w/<$h{$&}>/g;
say $u;
my $r = { x => [10, 20] };
my $v = "1";
$v =~ s/(\d)/$r->{x}[$1]/;
say $v;
