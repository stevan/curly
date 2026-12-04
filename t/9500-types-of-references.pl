# A reference to a typed container is of the type of its stamp: to a sub, back from one, and stored through (D377).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my Int @ints = (1, 2, 3);
say total(\@ints);
my ArrayRef[Int] $r = \@ints;
push @$r, 4;
$r->[0] = 10;
say "@ints ", total($r);
my Str %name = (a => "x");
my HashRef[Str] $h = \%name;
$h->{b} = "y";
say join ",", map { "$_=$name{$_}" } sort keys %name;
sub evens(Int $upto) returns ArrayRef[Int] {
    my Int @e = grep { $_ % 2 == 0 } 1 .. $upto;
    return \@e;
}
my ArrayRef[Int] $e = evens(8);
say "@$e ", total(evens(4));
sub index_of(ArrayRef[Str] $words) returns HashRef[Int] {
    my Int %at;
    $at{ $words->[$_] } = $_ for 0 .. $#$words;
    return \%at;
}
my Str @w = ("a", "b", "c");
my $at = index_of(\@w);
say join ",", map { "$_=$at->{$_}" } sort keys %$at;
