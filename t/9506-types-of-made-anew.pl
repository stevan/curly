# A [ ... ] at a typed place is a new container, stamped each time it is made; a copy of a typed container has no stamp until one is written at a typed place (D377, D374).
use v5.42;
my ArrayRef @rows;
for my Int $i (1 .. 3) {
    my ArrayRef[Int] $row = [$i, $i * 2];
    push @rows, $row;
}
say join "|", map { "@$_" } @rows;
my Int @ints = (1, 2);
my ArrayRef[Int] $copy = [@ints];
push @$copy, 3;
say "@ints / @$copy";
my $loose = [@ints];
push @$loose, "four";
say "@$loose";
sub maker() {
    return sub() returns ArrayRef[Str] { return ["new"]; };
}
my $make = maker();
my ArrayRef[Str] $one = $make->();
my ArrayRef[Str] $two = $make->();
push @$one, "more";
say "@$one / @$two";
