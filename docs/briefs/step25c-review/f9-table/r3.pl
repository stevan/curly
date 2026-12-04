use v5.42;
use experimental "class";
class Shape { method add(ArrayRef[Int] $xs) { my $t = 0; $t += $_ for @$xs; return $t } }
class Square :isa(Shape) { field $side :param; method add(ArrayRef[Num] $xs) { my $t = 0; $t += $_ for @$xs; return $t * 2 } }
my Shape $s = Square->new(side => 3); my Int @ints = (1, 2, 3);
say $s->add(\@ints);
