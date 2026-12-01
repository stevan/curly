use v5.42;
use utf8;
use experimental 'class';
class Bag :repr(HASH) { }
my $k = "a" . ("é" x 150);
my $b1 = Bag->new($k, 1, $k, 2);
