use v5.42;
my $s = "a" x 60;
$s .= "bcdef";   # 65 bytes: a new buffer with room for 130
my $t = $s;      # copies the value: the same rt_str
$s .= "gh";      # 67: a new header over the same bytes
say length($s), " ", length($t);
