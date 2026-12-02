# inc: t/6711-mod-roles.lib
# T864: a role's method in a class of another file keeps its own file's variables, package, names and lines.
use v5.42;
use experimental 'class';
use Counted;
my $count = 5;
class Thing :does(Counted) {
    method mine {
        return $count;
    }
}
my $t = Thing->new;
say $t->tick;
say $t->tick;
say $t->mine;
say $t->where;
say $t->help;
say $t->start;
say $t does Counted ? "does" : "does not";
