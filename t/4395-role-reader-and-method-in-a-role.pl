# kind: refused
# the roles perl warns (Method x redefined) and takes the reader.
use v5.42;
use experimental 'class';
role R { field $x :reader = "reader"; method x { "method" } }
