use v5.42;
use experimental 'class';
use Counted;
my $count = 5;
class Thing :does(Counted) {
    method mine() { return $count; }
}
my $t = Thing->new;
say $t->tick;
say $t->mine;
say $t->where;
say $t->help;
$t->boom;
