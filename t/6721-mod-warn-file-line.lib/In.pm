use v5.42;
package In;
warn "w";
say __FILE__, " ", __LINE__;
sub w() {
    warn "in w";
    return;
}
w();
