# kind: fault
# inc: t/6795-mod-fault-tail-handle.lib
# file: in.txt=one\ntwo\n
# T870: a die out of a module while a file's handle that gave a line lives: perl's tail names the handle, which a collector cannot know (D279).
use v5.42;
use Kept;
