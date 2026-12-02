use v5.42;
use experimental 'class';
my $made = 0;
package Stack::Util {
    sub describe($s) {
        return "stack of " . $s->size . " (" . $made . " made)";
    }
}
class Stack {
    field @items;
    ADJUST {
        $made++;
    }
    method push($x) {
        push @items, $x;
        return;
    }
    method pop() {
        die "empty stack\n" unless @items;
        return pop @items;
    }
    method size() {
        return scalar @items;
    }
    sub of($class, @xs) {
        my $s = $class->new;
        $s->push($_) for @xs;
        return $s;
    }
}
