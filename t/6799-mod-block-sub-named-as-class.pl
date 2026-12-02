# kind: refused
# perl calls the sub for the bare name in the block (T876).
use v5.42;
use experimental 'class';
class Kk { }
class Other { }
package Pp {
    sub Kk() {
        return "Other";
    }
    sub mk() {
        return Kk->new;
    }
}
