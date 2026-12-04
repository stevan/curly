# kind: refused
# Maybe, ArrayRef and HashRef alone take a type in brackets.
use v5.42;
use experimental "class";
class Box { }
my Box[Int] $bx = Box->new;
