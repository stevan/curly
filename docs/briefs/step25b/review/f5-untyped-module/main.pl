use v5.42;
use Journal;
sub total(ArrayRef[Int] $xs) { my $t = 0; $t += $_ for @$xs; return $t }
Journal::note(3);
Journal::note(4);
say total(Journal::entries());    # adopts Journal's own array
say Journal::note("checked");      # faults, at Journal.pm line 6 (the push)
