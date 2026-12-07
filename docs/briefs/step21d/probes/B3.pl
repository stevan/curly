use v5.42;
{
    if (open(my $fh, ">", "f")) {
        print $fh "hello";
    }
}
my $n = -s "f";
say "size $n";
