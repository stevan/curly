# kind: refused
# inc: t/6779-mod-module-class-no-experimental.lib
# perl does not compile it (T863): the pragma is the main file's alone.
use v5.42;
use experimental 'class';
use M;
