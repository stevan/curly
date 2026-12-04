# [ ... ] and { ... } written at a typed place are made with its stamp: an assignment, a default, an argument, what a sub returns (D377).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my ArrayRef[Int] $r = [1, 2, 3];
say total($r), " ", total([4, 5, 6]);
my @words = ("7", "8");
say total([map { int($_) } @words]);
my @plain = (1, 2);
say total([@plain]), " ", total([@plain, 3, @plain]);
$r = [];
push @$r, 5;
push @$r, 6;
say "@$r";
my HashRef[Str] $h = { a => "x", b => "y" };
$h = { (map { ($_ => $h->{$_}) } sort keys %$h), c => "z" };
say join ",", map { "$_=$h->{$_}" } sort keys %$h;
my HashRef[Num] $price = {};
$price->{pear} = 1.5;
$price->{fig} = 2;
say $price->{pear} + $price->{fig};
sub squares(Int $n) returns ArrayRef[Int] {
    return [map { $_ * $_ } 1 .. $n];
}
sub pair(Str $k, Int $v) returns HashRef[Int] {
    return { $k => $v };
}
sub last_one(Int $n) returns ArrayRef[Int] { [$n] }
say total(squares(3)), " ", pair("k", 9)->{k}, " ", total(last_one(4));
sub count(ArrayRef[Int] $xs = [1, 2]) { return scalar(@$xs); }
sub count_or(ArrayRef[Int] $xs //= [1, 2, 3]) { return scalar(@$xs); }
say count(), count([]), count_or(undef), count_or([1]);
my ArrayRef[Int] $again = ([8, 9]);
say total($again);
