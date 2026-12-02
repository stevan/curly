# inc: t/6926-mod-import-own-call.lib
# D350: a module calls its own export by its bare name, above and below it, and the export a sub of its file.
use v5.42;
use Ev qw(even);
say even(10) ? "even" : "odd";
say even(7) ? "even" : "odd";
