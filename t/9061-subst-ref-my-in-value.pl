# kind: refused
# perl takes it; a my begins a statement here (D362).
use v5.42;
my $s = "ab";
my $c = (my $u = $s) =~ s/a/b/;
