use v5.42;
# rename and unlink of a file open for writing, then -s of the NEW name / a recreated file.
open(my $o, '>', "a") or die; print {$o} "hello";
rename("a", "b") or die;
say "b: ", -s "b";            # perl: 0 (5 bytes still in perl's buffer). "b" is the open file under another name.
print {$o} "x" x 9000;
say "b: ", -s "b";            # perl: 8192
close($o);
say "b: ", -s "b";
open($o, '>', "c") or die; print {$o} "x" x 10000; unlink("c") or die;
open(my $o2, '>', "c") or die; print {$o2} "abc"; close($o2);
say "c: ", -s "c";            # 3: a different file from the unlinked one, which is still open
close($o);
