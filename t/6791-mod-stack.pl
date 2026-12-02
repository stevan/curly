# inc: t/6791-mod-stack.lib
# A class and a package block in one module, the block's sub reading the file's variable an ADJUST counts in; a die caught in the main file.
use v5.42;
use experimental 'class';
use Stack;
my $s = Stack->new;
$s->push(1);
$s->push(2);
say $s->pop;
say $s->size;
say Stack::Util::describe($s);
my $t = Stack->of(7, 8, 9);
say $t->size;
try {
    Stack->new->pop;
}
catch ($e) {
    print "caught: $e";
}
