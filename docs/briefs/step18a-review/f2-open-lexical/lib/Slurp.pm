use v5.42;
package Slurp;
sub first_line($path) {
    open(my $fh, '<', $path);
    my $line = <$fh>;
    close($fh);
    return $line;
}
sub put($path, $text) {
    open(my $fh, '>', $path);
    print {$fh} $text;
    close($fh);
    return;
}
