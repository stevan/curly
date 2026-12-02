use v5.42;
use Shape;
use Other;
say Shape->new->hi;
sub Shape() { "Other" }
say Shape->new->hi;
