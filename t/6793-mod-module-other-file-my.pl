# kind: refused
# inc: t/6793-mod-module-other-file-my.lib
# perl does not compile the module: a my of the main file is not the module's (T853).
use v5.42;
use M;
my $shared = 1;
