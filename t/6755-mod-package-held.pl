# kind: refused
# perl puts the sub where every object finds it (T873).
use v5.42;
package UNIVERSAL {
    sub describe($self) {
        return "any";
    }
}
