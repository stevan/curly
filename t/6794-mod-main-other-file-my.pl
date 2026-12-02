# kind: refused
# inc: t/6794-mod-main-other-file-my.lib
# perl does not compile it: a my of a module is not the main file's (T853).
use v5.42;
use M;
say $shared;
