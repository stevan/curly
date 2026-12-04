use v5.42;
sub count(              $xs) { return scalar(@$xs) }
sub halve(              $xs) { $xs->[0] = $xs->[0] / 2; return }
my $v = [3, 4];
say count($v);
halve($v);
say "@$v";
