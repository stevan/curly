# kind: refused
# perl dies at the call (T854): Undefined subroutine &Q::helper.
use v5.42;
package Q;
say helper();
