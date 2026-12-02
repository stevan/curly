use v5.42;
use experimental 'class';
class Kk { method hi() { return "hi from Kk"; } }
class Other { method hi() { return "hi from Other"; } }
package Pp { sub Kk() { return "Other"; } sub mk() { return Kk->new; } }
say Pp::mk()->hi;
say Kk->new->hi;
