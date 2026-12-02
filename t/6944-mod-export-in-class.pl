# kind: refused
# inc: t/6944-mod-export-in-class.lib
# In a class perl makes the sub a method as well: Opt->some runs (D350.3).
use v5.42;
use experimental 'class';
use Opt;
