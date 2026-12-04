# kind: refused
# ArrayRef and HashRef are the references whose container has a type.
use v5.42;
my CodeRef[Int] $c = sub { 1 };
