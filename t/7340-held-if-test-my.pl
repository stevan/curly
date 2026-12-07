# kind: fault
# T998: a my in an if's test lives until the block round the if ends, to perl. No cycle. perl: size 0.
use v5.42;
if (open(my $fh, ">", "f")) {
    print $fh "hello";
}
my $n = -s "f";
say "size $n";
