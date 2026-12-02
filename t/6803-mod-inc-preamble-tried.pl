# kind: refused
# inc: t/6803-mod-inc-preamble-tried.lib
# perl's Encode::Config tries Encode::ConfigLocal, and finds the program's (T877).
use v5.42;
say 1;
