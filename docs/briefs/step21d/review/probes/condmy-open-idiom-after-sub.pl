use v5.42;
sub put($name) {
    if (open(my $fh, ">", $name)) {
        print $fh "hello";
    }
    return 1;
}
put("f");
my $n = -s "f";
say "size $n";
