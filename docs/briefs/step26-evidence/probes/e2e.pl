use v5.42;
sub is_num(Str $s) returns Bool { return scalar($s =~ /^\d+$/) }
say "[", is_num("ab"), "]";
