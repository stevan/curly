# kind: refused
# the roles perl calls the sub for the name after does (T876).
use v5.42;
use experimental 'class';
package Mm;
role Rr { }
role Qq { }
class Kk :does(Rr) { }
sub Rr() {
    return "Qq";
}
