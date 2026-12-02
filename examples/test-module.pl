# inc: examples/test-module.lib
# A Test module written in the language and used by bare names (step 18d,
# D349, D350): ok, is and the rest are Test's subs, imported for this file.
use v5.42;
use experimental 'class';
use Test qw(ok is isnt is_deeply done_testing);

class Stack {
    field @items;
    method push ($x) {
        push @items, $x;
        return $self;
    }
    method pop {
        return pop @items;
    }
    method size {
        return scalar(@items);
    }
    method peek_ok ($want) {
        # An import is seen in a class of the file too.
        return is($items[-1], $want, "the top is $want");
    }
}

sub squares ($n) {
    return [map { $_ * $_ } 1 .. $n];
}

my $s = Stack->new;
ok($s->size == 0, 'a new stack is empty');
$s->push(1)->push(2)->push(3);
is($s->size, 3, 'three pushed');
$s->peek_ok(3);
is($s->pop, 3, 'the last in is the first out');
isnt($s->pop, 3, 'and then another');
is_deeply(squares(4), [1, 4, 9, 16], 'squares, as a list');
is_deeply({ a => [1, 2], b => { c => 3 } }, { b => { c => 3 }, a => [1, 2] }, 'nested data');
is('got', 'want', 'a failure says what it got');
my $all = done_testing();
say $all ? 'all passed' : 'some failed';
