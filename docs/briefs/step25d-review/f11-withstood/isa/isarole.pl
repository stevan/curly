use v5.42;
use experimental "class";
role Named { method name() { return "n" } } class L :does(Named) { } my Named $r = L->new; say $r isa Named ? "y" : "n";
