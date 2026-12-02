use v5.42;
use experimental 'class';
package Mm;
role Rr { method r() { return "r"; } }
role Qq { method q() { return "q"; } }
class Kk :does(Rr) { }
sub Rr() { return "Qq"; }
my $o = Kk->new;
say $o does Rr ? "does Rr" : "does not Rr";
