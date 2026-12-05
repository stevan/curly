use v5.42;
sub is_num(Str $s) returns Bool { return !!($s =~ /^\d+$/) }
say "[", is_num("ab"), "]";
