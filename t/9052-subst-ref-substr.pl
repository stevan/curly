# kind: refused
# perl changes $s through substr (D254).
use v5.42;
my $s = "ab";
substr($s, 0, 1) =~ s/a/b/;
