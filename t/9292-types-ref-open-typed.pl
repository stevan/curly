# kind: refused
# open stores a file handle (T949).
use v5.42;
my Maybe[Int] $fh;
open($fh, "<", "/etc/hostname");
