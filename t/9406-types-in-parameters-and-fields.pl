# A typed slurpy parameter and a typed array or hash field (D374, D380).
use v5.42;
use experimental "class";
sub total(Int @rest) returns Int {
    my Int $t = 0;
    $t += $_ for @rest;
    return $t;
}
sub labels(Str $sep, Str %of) returns Str {
    return join $sep, map { "$_=$of{$_}" } sort keys %of;
}
my Int @some = (4, 5);
say total(), " ", total(1, 2, 3), " ", total(@some, 6);
say labels(";", a => "x", b => 2);
class Bag {
    field Int @items;
    field Str %names = (first => "one");
    field Num @weights = (1.5, 2);
    method add($v) { push @items, $v; return scalar(@items); }
    method name($k, $v) { $names{$k} = $v; return join ",", sort keys %names; }
    method heaviest returns Num { my Num $w = $weights[1]; return $w; }
}
my $bag = Bag->new;
say $bag->add(1), " ", $bag->add(2);
say $bag->name("second", "two");
say $bag->heaviest;
my $other = Bag->new;
say $other->add(7);
