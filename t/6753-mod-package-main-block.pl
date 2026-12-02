# kind: refused
# perl puts the subs in main (T873).
use v5.42;
package main {
    sub helper() {
        return 1;
    }
}
