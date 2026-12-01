# kind: refused
# perl 5.42 and the roles perl read the file's $x in every default below (T828): file file field.
use v5.42;
use experimental 'class';
my $x = "file";
class C { field $p1 = $x; field $x = "field"; field $q1 = $x; }
