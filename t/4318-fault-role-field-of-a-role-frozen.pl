# kind: fault
use v5.42;
use experimental 'class';
role Bag { field @items = (1, 2); method each_item($f) { for my $i (@items) { $f->($i) } return } method add($x) { push @items, $x } }
class Box :does(Bag) { }
say(1);
my $bx = Box->new;
$bx->each_item(sub ($i) { $bx->add(9) if $i == 1 });
say(2);
