use v5.42;
# Where one value is wanted perl's split counts each group's capture too.
my $n = split /(,)/, "a,b";
say $n;                 # perl: 3 (two fields and one capture)
$n = split /(,)(x)?/, "a,b";
say $n;                 # perl: 4 (the undef counts: it is not trailing)
