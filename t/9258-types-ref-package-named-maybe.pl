# kind: refused
# A package is not named for a type: with one, perl takes my Maybe $x; as it stands (T946).
use v5.42;
package Maybe {
    sub f() { return 1; }
}
