# kind: dies
# inc: t/6716-mod-die-stdin-newline.lib
# stdin: a\nb\n
# T870: and when the message ends in a newline, the tail names it still.
use v5.42;
use Reads;
