# kind: refused
# the roles perl runs it: Q is a role of its own.
use v5.42;
use experimental 'class';
role R { role Q { } }
