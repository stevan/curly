use v5.42;
use experimental "class";
role R { field Int $n :param :reader :writer = 1; }
class C :does(R) { }
say C->new(n => "s")->n;
