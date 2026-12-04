use v5.42;
use experimental "class";
role Named { method name() returns Str { return "n" } } class K { } class L :isa(K) :does(Named) { } my K $k = L->new; my $u = $k; if ($k does Named) { say $u->name; } my Named $r = L->new; say $r isa K ? "isa K" : "no"; say $r isa L ? "isa L" : "no";
