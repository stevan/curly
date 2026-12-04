# kind: refused
# A requirement takes no signature: perl has nowhere to write one (D388, T809).
use v5.42;
use experimental "class";
role Named { method name() returns Str; }
