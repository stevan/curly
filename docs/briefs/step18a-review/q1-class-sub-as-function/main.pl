use v5.42;
use Shape;
say Shape::label("x");
say Shape::make("Other")->name;
my $f = \&Shape::make;
say $f->("Other")->name;
say Shape::name(Shape->new);
