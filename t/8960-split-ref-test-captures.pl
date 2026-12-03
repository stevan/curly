# kind: refused
# perl says true of a split whose list is empty (T912).
use v5.42;
say "true" if split /(a)?./, "a";
