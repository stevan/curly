# A typed reference as a loop's variable, a field and a parameter of a method (D377).
use v5.42;
use experimental "class";
class Matrix {
    field ArrayRef[Num] $cells :param :reader;
    field ArrayRef[Str] $labels = ["x", "y"];
    field HashRef[Int] $seen = {};
    method label(Int $i) returns Str { return $labels->[$i] // "?"; }
    method scale(Num $by) returns ArrayRef[Num] {
        return [map { $_ * $by } @$cells];
    }
    method saw(Str $k) returns Int { return ++$seen->{$k}; }
}
my Num @c = (1, 2.5);
my $m = Matrix->new(cells => \@c);
my ArrayRef[Num] $twice = $m->scale(2);
say "@$twice ", $m->label(1), $m->label(5), " ", $m->saw("a"), $m->saw("a");
push @c, 4;
say scalar(@{ $m->cells });
my Int @a = (1, 2);
my Int @b = (3);
for my ArrayRef[Int] $row (\@a, \@b) {
    say scalar(@$row);
}
