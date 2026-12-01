use v5.42;
use experimental 'class';
class Box :repr(SCALAR) { }
class Row :repr(ARRAY) { }
class Bag :repr(HASH) { method keys () { join ",", sort keys %$self } }
my $v = 1;
my $bx = Box->new($v);
$v = 2;
say $$bx;
$$bx = 7;
say $v;
my @a = (1, [10]);
my $s = Row->new(@a);
$a[0] = 5;
$a[1][0] = 11;
say "$s->[0] $s->[1][0]";
$s->[1][0] = 12;
say $a[1][0];
my %h = (a => 1, b => 2);
my $g = Bag->new(%h);
$h{c} = 3;
say $g->keys;
$g->{d} = 4;
say join ",", sort keys %h;
my $g2 = Bag->new(%h, a => 9);
say "dup ok?";
