# kind: refused
# perl calls the sub for the bare name in its package: Kk->new makes an Other (T876).
use v5.42;
use experimental 'class';
package Mm;
class Kk { }
class Other { }
sub Kk() {
    return "Other";
}
say ref(Kk->new);
