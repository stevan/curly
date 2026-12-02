use v5.42;
package Test;
# A module of tests (step 18d, D349, D350): each sub marked :export is one a
# file that says `use Test qw(...)` calls by its bare name. The count is the
# file's own, and no sub of another file reaches it but through these.
my $count = 0;
my $failed = 0;

sub ok :export ($test, $name) {
    $count++;
    if ($test) {
        say "ok $count - $name";
    } else {
        $failed++;
        say "not ok $count - $name";
    }
    return $test;
}

sub is :export ($got, $want, $name) {
    my $same = ok($got eq $want, $name);
    if (!$same) {
        say "#   got: $got";
        say "#  want: $want";
    }
    return $same;
}

sub isnt :export ($got, $unwanted, $name) {
    return ok($got ne $unwanted, $name);
}

sub is_deeply :export ($got, $want, $name) {
    return ok(same($got, $want), $name);
}

sub done_testing :export () {
    say "1..$count";
    if ($failed) {
        say "# $failed of $count failed";
    }
    return $failed == 0;
}

# Not exported: Test::same(...) to another file, same(...) here.
sub same ($x, $y) {
    if (ref($x) ne ref($y)) {
        return 0;
    }
    if (ref($x) eq 'ARRAY') {
        if (scalar(@$x) != scalar(@$y)) {
            return 0;
        }
        for my $i (0 .. scalar(@$x) - 1) {
            if (!same($x->[$i], $y->[$i])) {
                return 0;
            }
        }
        return 1;
    }
    if (ref($x) eq 'HASH') {
        if (scalar(keys %$x) != scalar(keys %$y)) {
            return 0;
        }
        for my $k (sort keys %$x) {
            if (!exists $y->{$k} || !same($x->{$k}, $y->{$k})) {
                return 0;
            }
        }
        return 1;
    }
    return $x eq $y;
}

1;
