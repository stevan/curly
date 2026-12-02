# inc: t/6789-mod-argv.lib
# args: a b
# env: HOME=/h
# One @ARGV and one %ENV for every file: a module changes it before the main file reads it.
use v5.42;
use Args;
say scalar(@ARGV), " ", $ARGV[0];
push @ARGV, "c";
say Args::count();
say Args::home() eq $ENV{HOME} ? "same env" : "different";
