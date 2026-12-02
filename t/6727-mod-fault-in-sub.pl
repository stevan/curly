# kind: fault
# inc: t/6727-mod-fault-in-sub.lib
# A fault in a module's sub, called from the main file, names the module's file and line.
use v5.42;
use Bad;
say "main";
say Bad::f([1]);
