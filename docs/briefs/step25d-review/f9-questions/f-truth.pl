use v5.42;
use experimental "class"; class C { field $v :param; method v() { return $v } } my Maybe[C] $o = C->new(v => 0); say $o ? "true" : "false"; my Maybe[ArrayRef] $r = []; say $r ? "true" : "false"; my Maybe[CodeRef] $f = sub { 0 }; say $f ? "true" : "false"; my Maybe[HashRef] $h = {}; say $h ? "true" : "false";
