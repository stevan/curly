# inc: t/6922-mod-import-in-class.lib
# D350 (T848): an import is seen in a class of the file, in a method and a class method, and is not a method of it.
use v5.42;
use experimental 'class';
use Test qw(ok is);
class Stack {
    field @items;
    method push ($x) {
        push @items, $x;
        return $self;
    }
    method check ($n) {
        return is(scalar(@items), $n, "holds $n");
    }
    sub make ($class) {
        ok(1, "in a class method");
        return $class->new;
    }
}
my $s = Stack->make;
$s->push(1)->push(2);
$s->check(2);
