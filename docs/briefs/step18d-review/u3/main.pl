use v5.42;
package Q { sub _($t) { "Q::_ $t" } sub g($t) { _($t) } }
sub h($t) { "main h" }
say Q::g(1);
say Q::_(2);
