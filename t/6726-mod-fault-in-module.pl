# kind: fault
# inc: t/6726-mod-fault-in-module.lib
# A fault in a module's statements names the module's file, and has no tail.
use v5.42;
use Bad;
say "never";
