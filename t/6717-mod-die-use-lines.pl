# kind: dies
# inc: t/6717-mod-die-use-lines.lib
# T870: the tail names the line of the use's semicolon.
use v5.42;
use
  Empty

  ;
say "never";
