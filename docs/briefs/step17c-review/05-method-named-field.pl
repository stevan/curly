use v5.42;
use experimental 'class';

# A method named `field` (perl's class and 17a take it).
class Rec :repr(HASH) {
    method field ($k) { return $self->{$k} }
}
say Rec->new(a => 1)->field("a");
