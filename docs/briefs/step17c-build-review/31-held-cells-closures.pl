use v5.42;
use experimental 'class';
class Box :repr(SCALAR) { method get () { $$self } method set ($v) { $$self = $v; return } }
class Row :repr(ARRAY) { method all () { join ",", @$self } }
my $v = 1;
my $rv = \$v;
my $bump = sub { $v++ };
my $bx = Box->new($v);
my $row = Row->new($v, $$rv);
$bump->();
$$rv = 10;
say $bx->get, " ", $row->all, " ", $v;
$bx->set(5);
say $v;
my @arr = (1, 2);
my $ra = \@arr;
my $r2 = Row->new(@$ra);
push @arr, 3;
$r2->[0] = 9;
say $r2->all, " ", join(",", @arr);
my %h = (a => 1);
my $rh = \%h;
@arr = (0, 0, 0);
say $r2->all;
