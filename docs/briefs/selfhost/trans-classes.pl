# compiler/src/trans.ts, ported to Curly: a transliteration's two lists
# to the table the runtime walks (step 20a; D351, D358). Each case from
# stdin, one a line (see dump.ts), and its table or its refusal, in the
# form dump.ts prints, so the two can be held to each other. This is
# trans.pl with its records as classes in place of hashes, to time the
# difference (README.md). A Curly
# program, so a Perl one: perl 5.42 runs it as it is, and curlyc compiles
# it (README.md, run.sh).
use v5.42;
use open ":std", ":encoding(UTF-8)";
use experimental 'class';

# The records of the pass, as classes: fixed fields, read by their
# readers, where trans.pl has a hash for each.
class Pos {
    field $line :param :reader;
    field $col :param :reader;
}
class Atom {
    field $c :param :reader;
    field $pos :param :reader;
    field $hyphen :param :reader;
}
class Seg {
    field $lo :param :reader;
    field $hi :param :reader;
    field $pos :param :reader;
}
class Piece {
    field $lo :param :reader;
    field $hi :param :reader;
    field $kind :param :reader;
    field $to :param :reader;
}

# What a range's characters become, as runtime/rt.h numbers it.
my $IDENTITY = 0;
my $LINEAR = 1;
my $CONSTANT = 2;
my $DELETE = 3;

my %ESCAPES = (n => 10, t => 9, r => 13, f => 12, b => 8, a => 7, e => 27);
my $CASE_ESCAPES = "ULulQEF";

# A refusal: its position and its message, thrown as one line.
sub refuse ($message, $pos) {
    # (A method call is not interpolated: "$pos->line" is the object and text.)
    die $pos->line . ":" . $pos->col . ":$message\n";
}

sub is_octal ($c) {
    return $c =~ /^[0-7]$/;
}
sub is_hex ($c) {
    return $c =~ /^[0-9A-Fa-f]$/;
}
sub is_word_char ($c) {
    return $c =~ /^[A-Za-z0-9_]$/;
}
sub shown ($c) {
    return $c >= 0x21 && $c <= 0x7e ? chr($c) : sprintf("U+%04X", $c);
}

# A list's text, between its delimiters, to its characters and ranges in
# order. `$which` names it in a message.
sub read_list ($body, $at, $which) {
    my @cs = split //, $body;
    my @ps;
    my $line = $at->line;
    my $col = $at->col;
    for my $ch (@cs) {
        push @ps, Pos->new(line => $line, col => $col);
        if ($ch eq "\n") {
            $line += 1;
            $col = 1;
        }
        else {
            $col += 1;
        }
    }
    my $i = 0;
    my @atoms;
    my $braced = sub ($where, $lead, $ok, $base) {
        $i += 1;
        my $digits = "";
        while ($i < scalar(@cs) && $ok->($cs[$i])) {
            $digits .= $cs[$i];
            $i += 1;
        }
        if ($digits eq "" || $i >= scalar(@cs) || $cs[$i] ne "}") {
            refuse("$lead...}: " . ($base == 16 ? "hex" : "octal") . " digits between the braces, and nothing else", $where);
        }
        $i += 1;
        my $n = $base == 16 ? hex($digits) : oct($digits);
        if ($n > 0x10ffff || ($n >= 0xd800 && $n <= 0xdfff)) {
            refuse("$lead$digits} is not a character: a surrogate, or past U+10FFFF", $where);
        }
        return $n;
    };
    while ($i < scalar(@cs)) {
        my $where = $ps[$i];
        my $ch = $cs[$i];
        if ($ch eq '$' || $ch eq '@') {
            refuse("'$ch' in $which of a tr: tr interpolates nothing, so perl takes it for the character (T902); write \\$ch for it", $where);
        }
        if ($ch ne "\\") {
            push @atoms, Atom->new(c => ord($ch), pos => $where, hyphen => $ch eq "-");
            $i += 1;
            next;
        }
        $i += 1;
        my $e = $i < scalar(@cs) ? $cs[$i] : "";
        if ($e eq "") {
            refuse("a backslash at the end of $which of a tr", $where);
        }
        if (exists $ESCAPES{$e}) {
            push @atoms, Atom->new(c => $ESCAPES{$e}, pos => $where, hyphen => 0);
            $i += 1;
        }
        elsif (is_octal($e)) {
            my $digits = "";
            while (length($digits) < 3 && $i < scalar(@cs) && is_octal($cs[$i])) {
                $digits .= $cs[$i];
                $i += 1;
            }
            if (length($digits) < 3 && $i < scalar(@cs) && $cs[$i] =~ /^[0-9]$/) {
                my $padded = ("0" x (3 - length($digits))) . $digits;
                refuse("\\$digits$cs[$i]: an octal escape that $cs[$i] cuts short, and perl warns: write \\$padded", $where);
            }
            push @atoms, Atom->new(c => oct($digits), pos => $where, hyphen => 0);
        }
        elsif ($e eq "x" && $i + 1 < scalar(@cs) && $cs[$i + 1] eq "{") {
            $i += 1;
            push @atoms, Atom->new(c => $braced->($where, "\\x{", \&is_hex, 16), pos => $where, hyphen => 0);
        }
        elsif ($e eq "x") {
            $i += 1;
            my $digits = "";
            while (length($digits) < 2 && $i < scalar(@cs) && is_hex($cs[$i])) {
                $digits .= $cs[$i];
                $i += 1;
            }
            if (length($digits) != 2) {
                refuse("\\x$digits: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}", $where);
            }
            push @atoms, Atom->new(c => hex($digits), pos => $where, hyphen => 0);
        }
        elsif ($e eq "o" && $i + 1 < scalar(@cs) && $cs[$i + 1] eq "{") {
            $i += 1;
            push @atoms, Atom->new(c => $braced->($where, "\\o{", \&is_octal, 8), pos => $where, hyphen => 0);
        }
        elsif ($e eq "N" && $i + 3 < scalar(@cs) && $cs[$i + 1] eq "{" && $cs[$i + 2] eq "U" && $cs[$i + 3] eq "+") {
            $i += 3;
            push @atoms, Atom->new(c => $braced->($where, "\\N{U+", \&is_hex, 16), pos => $where, hyphen => 0);
        }
        elsif (index($CASE_ESCAPES, $e) >= 0) {
            refuse("\\$e in $which of a tr: perl knows no case escape there, warns that it passes it through, and takes the letter (T920)", $where);
        }
        elsif (is_word_char($e)) {
            refuse("\\$e in $which of a tr is no escape perl knows there: it warns, and takes the letter (T902)", $where);
        }
        elsif ($e eq "\n" || $e eq "\t") {
            refuse("a backslash before " . ($e eq "\n" ? "the end of a line" : "a tab") . " is not in the language", $where);
        }
        else {
            # A backslash before any other character is that character:
            # `\-`, `\\`, the delimiter, a blank, punctuation (T917).
            push @atoms, Atom->new(c => ord($e), pos => $where, hyphen => 0);
            $i += 1;
        }
    }
    # A `-` written as itself, between two characters, makes a range; first
    # or last it is itself (T907). One hard after a range, and not last, is
    # a death to perl (T920).
    my @segs;
    my $k = 0;
    my $after_range = 0;
    while ($k < scalar(@atoms)) {
        my $a1 = $atoms[$k];
        if ($k + 2 < scalar(@atoms) && $atoms[$k + 1]->hyphen) {
            my $to = $atoms[$k + 2];
            if ($a1->c > $to->c) {
                refuse("the range " . shown($a1->c) . "-" . shown($to->c) . " in $which of a tr runs downward: perl dies, 'Invalid range' (T907)", $a1->pos);
            }
            push @segs, Seg->new(lo => $a1->c, hi => $to->c, pos => $a1->pos);
            $k += 3;
            $after_range = 1;
            next;
        }
        if ($after_range && $a1->hyphen && $k + 1 < scalar(@atoms)) {
            refuse("a '-' hard after a range in $which of a tr, and not last: perl dies, 'Ambiguous range in transliteration operator' (T920); write \\- for the character", $a1->pos);
        }
        push @segs, Seg->new(lo => $a1->c, hi => $a1->c, pos => $a1->pos);
        $after_range = 0;
        $k += 1;
    }
    return \@segs;
}

sub size ($segs) {
    my $n = 0;
    for my $s ($segs->@*) {
        $n += $s->hi - $s->lo + 1;
    }
    return $n;
}

# The character at place `$k` of a list, by its ranges, and how many are
# left in its range from there.
sub char_at ($segs, $k) {
    my $p = 0;
    for my $s ($segs->@*) {
        my $n = $s->hi - $s->lo + 1;
        if ($k < $p + $n) {
            return [$s->lo + ($k - $p), $p + $n - $k];
        }
        $p += $n;
    }
    die "internal: a place past the end of a list\n";
}

# `$pieces` with what earlier ones already hold taken out: a character
# given twice takes its first place (T907).
sub first_wins ($pieces) {
    my @held;
    my @out;
    for my $p ($pieces->@*) {
        my @parts = ($p);
        for my $h (@held) {
            my $lo = $h->[0];
            my $hi = $h->[1];
            my @next;
            for my $q (@parts) {
                if ($hi < $q->lo || $lo > $q->hi) {
                    push @next, $q;
                    next;
                }
                if ($q->lo < $lo) {
                    push @next, Piece->new(lo => $q->lo, hi => $lo - 1, kind => $q->kind, to => $q->to);
                }
                if ($q->hi > $hi) {
                    my $to = $q->kind == $LINEAR ? $q->to + ($hi + 1 - $q->lo) : $q->to;
                    push @next, Piece->new(lo => $hi + 1, hi => $q->hi, kind => $q->kind, to => $to);
                }
            }
            @parts = @next;
        }
        push @out, @parts;
        push @held, [$p->lo, $p->hi];
    }
    my @sorted = sort { $a->lo <=> $b->lo } @out;
    return \@sorted;
}

sub compile_trans ($word, $search, $search_at, $replacement, $replacement_at, $flags, $flags_at) {
    my %seen;
    for my $f (split //, $flags) {
        if (exists $seen{$f}) {
            refuse("/$f given twice", $flags_at);
        }
        $seen{$f} = 1;
        if (index("cdsr", $f) < 0) {
            refuse("'$f' after $word/// is no flag of perl's: perl does not compile it", $flags_at);
        }
    }
    my $c = exists $seen{c};
    my $d = exists $seen{d};
    my $s = exists $seen{s};
    my $r = exists $seen{r};
    my $S = read_list($search, $search_at, "the search list");
    my $R = read_list($replacement, $replacement_at, "the replacement list");
    my $slen = size($S);
    my $rlen = size($R);
    my $mode = $r ? "copy" : $rlen == 0 && !$d && !$s ? "count" : "change";
    if ($c) {
        # Under /c the table takes what the search list does not hold, and
        # perl maps each such character by its place among them (T903): one
        # character, or none, says it plainly.
        if ($rlen > 1) {
            refuse("under /c a replacement of more than one character: perl maps each character by its place in the complement of the search list (T903); write one character", $replacement_at);
        }
        if ($rlen == 1 && $d) {
            refuse("under /c and /d a replacement: perl makes the first character of the complement the replacement, and deletes the rest (T913); leave the replacement empty to delete them all", $replacement_at);
        }
        my @whole;
        for my $x ($S->@*) {
            push @whole, Piece->new(lo => $x->lo, hi => $x->hi, kind => $IDENTITY, to => 0);
        }
        my $held = first_wins(\@whole);
        # Neighbouring ranges joined: the runtime asks only whether a range
        # holds the character.
        my @ranges;
        for my $p ($held->@*) {
            my $n = scalar(@ranges);
            if ($n > 0 && $ranges[$n - 3] + 1 >= $p->lo) {
                $ranges[$n - 3] = $ranges[$n - 3] > $p->hi ? $ranges[$n - 3] : $p->hi;
            }
            else {
                push @ranges, $p->lo, $p->hi, $IDENTITY, 0;
            }
        }
        my $one = $rlen == 1 ? char_at($R, 0)->[0] : 0;
        my $ckind = $rlen == 1 ? $CONSTANT : $d ? $DELETE : $IDENTITY;
        return { ranges => \@ranges, complement => 1, ckind => $ckind, cto => $one, squeeze => $s, mode => $mode };
    }
    if ($rlen > $slen) {
        refuse("a replacement list longer than the search list: perl warns, and drops the rest (T907)", $replacement_at);
    }
    if ($d && $rlen > 0 && $rlen == $slen) {
        refuse("/d with a replacement as long as the search list: there is nothing for it to delete, and perl warns (T922)", $flags_at);
    }
    # Each character of the search list, by its place, to the character at
    # that place in the replacement; past its end, the last again, or
    # deleted under /d, or itself when the replacement is empty (T907,
    # T922).
    my @pieces;
    my $place = 0;
    for my $seg ($S->@*) {
        my $ch = $seg->lo;
        while ($ch <= $seg->hi) {
            my $n;
            my $kind;
            my $to;
            if ($place < $rlen) {
                my $at = char_at($R, $place);
                $n = $seg->hi - $ch + 1 < $at->[1] ? $seg->hi - $ch + 1 : $at->[1];
                $kind = $LINEAR;
                $to = $at->[0];
            }
            else {
                $n = $seg->hi - $ch + 1;
                $kind = $d ? $DELETE : $rlen == 0 ? $IDENTITY : $CONSTANT;
                $to = $rlen == 0 ? 0 : char_at($R, $rlen - 1)->[0];
            }
            push @pieces, Piece->new(lo => $ch, hi => $ch + $n - 1, kind => $kind, to => $to);
            $ch += $n;
            $place += $n;
        }
    }
    my $held = first_wins(\@pieces);
    # perl 5.42 answers by how it holds the string when a table makes a
    # character below U+0100 one past U+00FF (T910): refused, whichever way
    # the crossing comes.
    for my $p ($held->@*) {
        next if $p->lo > 0xff;
        my $top = $p->hi < 0xff ? $p->hi : 0xff;
        my $made = $p->kind == $LINEAR ? $p->to + ($top - $p->lo) : $p->kind == $CONSTANT ? $p->to : -1;
        if ($made > 0xff) {
            my $from = $p->lo + (0x100 - $p->to > 0 ? 0x100 - $p->to : 0);
            refuse("a tr that makes " . shown($p->kind == $LINEAR ? $from : $p->lo) . ", below U+0100, a character past U+00FF: perl 5.42's answer goes by how it holds the string (T910)", $search_at);
        }
    }
    # A written replacement that makes every character itself: perl never
    # touches the place, where every other tr makes it a string (T911).
    if ($rlen > 0 && !$d && !$s) {
        my $same = 1;
        for my $p ($held->@*) {
            $same = 0 unless $p->kind == $LINEAR && $p->to == $p->lo;
        }
        if ($same) {
            refuse("a replacement that makes every character itself: perl leaves the value as it is, where any other tr makes it a string (T911); to count, leave the replacement empty, $word/.../.../ with nothing between the last two", $replacement_at);
        }
    }
    my @ranges;
    for my $p ($held->@*) {
        push @ranges, $p->lo, $p->hi, $p->kind, $p->to;
    }
    return { ranges => \@ranges, complement => 0, ckind => 0, cto => 0, squeeze => $s, mode => $mode };
}

# ---- the cases, as dump.ts reads them

sub decoded ($s) {
    return join("", map { chr($_) } split /\./, $s);
}

while (defined(my $case = <STDIN>)) {
    chomp($case);
    next if $case eq "";
    my ($word, $s, $sl, $sc, $r, $rl, $rc, $flags, $fl, $fc) = split /\t/, $case, -1;
    try {
        my $t = compile_trans($word, decoded($s), Pos->new(line => $sl, col => $sc), decoded($r), Pos->new(line => $rl, col => $rc), $flags, Pos->new(line => $fl, col => $fc));
        say "ok $t->{mode} c=", ($t->{complement} ? 1 : 0), " ck=$t->{ckind} cto=$t->{cto} s=", ($t->{squeeze} ? 1 : 0), " ranges=", join(",", $t->{ranges}->@*);
    }
    catch ($e) {
        my ($line, $col, $message) = split /:/, $e, 3;
        chomp($message);
        say "refused $line:$col $message";
    }
}
