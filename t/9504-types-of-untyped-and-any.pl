# ArrayRef alone takes a reference to any array, a typed one too; ArrayRef[Any] is ArrayRef (D377).
use v5.42;
sub count(ArrayRef $xs) returns Int { return scalar(@$xs); }
sub keys_of(HashRef[Any] $h) returns Int { return scalar(keys %$h); }
sub loose(ArrayRef[Any] $xs) { push @$xs, "anything"; return scalar(@$xs); }
my Int @ints = (1, 2);
my ArrayRef[Int] $r = \@ints;
my ArrayRef $plain = $r;
my @any = (1, "two");
say count($r), count($plain), count(\@any), count([1, "x", [2]]);
my Str %h = (a => "b");
say keys_of(\%h), keys_of({ a => [1] });
say loose(\@any), " ", ref($r), " ", ref(\%h);
my ArrayRef[Any] $mixed = [1, "two", [3]];
say scalar(@$mixed);
