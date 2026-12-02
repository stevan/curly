use v5.42;
use experimental 'class';
package Mm;
class Kk { method hi() { return "hi from Kk"; } sub cm($c) { return "cm of $c"; } }
class Other { method hi() { return "hi from Other"; } sub cm($c) { return "Other cm of $c"; } }
sub Kk() { return "Other"; }
say Kk->new->hi;
say Kk->cm;
