use v5.42;
# Every annotation here is satisfied as the compiler sees it, and halve
# faults inside itself, storing a Num through an ArrayRef[Num].
sub count(ArrayRef[Int] $xs) { return scalar(@$xs) }
sub halve(ArrayRef[Num] $xs) { $xs->[0] = $xs->[0] / 2; return }
my $v = [3, 4];
say count($v);
halve($v);
say "@$v";
