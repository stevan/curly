use v5.42;
use experimental 'class';
role R { method make { __CLASS__->build(3) } }
class C :does(R) { field $n :param :reader; sub build ($class, $n) { $class->new(n => $n) } }
class D :isa(C) { sub build ($class, $n) { $class->new(n => $n * 10) } }
say C->new(n=>1)->make->n, " ", D->new(n=>1)->make->n, " ", ref D->new(n=>1)->make;
