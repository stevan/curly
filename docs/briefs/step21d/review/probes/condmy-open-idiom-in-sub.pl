use v5.42;
sub put($name) {
    if (open(my $fh, ">", $name)) {
        print $fh "hello";
    }
    my $n = -s $name;
    return $n;
}
say "size " . put("f");
