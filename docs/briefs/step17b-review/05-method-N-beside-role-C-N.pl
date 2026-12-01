use v5.42; use experimental 'class';
class C { method N { "m" } }
role C::N { }
class D :does(C::N) { }
say((D->new does C::N) ? 1 : 0);
