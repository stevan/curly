# kind: dies
# inc: t/6715-mod-die-stdin.lib
# stdin: a\nb\n
# T870: once a line of STDIN was read, every line of the tail names it.
use v5.42;
use Mid;
