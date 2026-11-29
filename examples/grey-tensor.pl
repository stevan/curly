# grey-static's numeric classes: Tensor, an n-dimensional array, with its tests and the core ones, from stevan/grey-static
# (a2f7ad5), lib/grey/static/datatypes/numeric/ (Tensor, Scalar, Vector,
# Matrix and Tensor::Ops), and t/grey/static/05-datatypes/ (000-tensor, 010-core).
# The classes are grey-static's text but for the bends (D8), each marked
# "bend:" and recorded in examples/BENDS.md, "grey-static's numeric
# classes": overloading is left out, so the tests of the operators are too;
# the lexical subs and Tensor::Ops are subs of the program; List::Util's
# reduce and POSIX's floor and ceil are written out; @$x is $x->@* (D108,
# 30 places, not marked); the Error class is the port's own. Its class methods (Tensor->initialize, Matrix->eye and the
# rest) are as written (D323). The tests are turned into calls of a small
# Test::More of the program's, by docs/briefs/grey-numeric-tests.py; each
# check prints what it saw, and perl's run is the expected output.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
use experimental 'class';

# bend: grey::static::error's Error class is not ported (Stevan: not
# wanted); the port's own has the one class method the classes call
class Error {
    sub throw ($class, %opts) { die "$opts{message}: $opts{hint}\n" }
}

class Tensor {
    # --------------------------------------------------------------------------
    # Overloads
    # --------------------------------------------------------------------------
    # NOTE: these might get annoying, might wanna remove the,
    # --------------------------------------------------------------------------
    # bend: use overload (...) left out: overloading is cut; the methods add,
    # sub, mul and the rest say each operator

    # --------------------------------------------------------------------------
    # bend: the useful lexical subs are subs of the program, after the class
    # (my sub, D160), called by their whole names here (D178)
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # Internal ND Array
    # --------------------------------------------------------------------------

    field $data  :param :reader;
    field $shape :param :reader;

    field @strides :reader;

    ADJUST {
        $data    = $data->get if $data isa Scalar;
        $shape   = [ map { $_ isa Scalar ? $_->get : $_ } $shape->@* ];
        @strides = main::tensor_calculate_strides($shape);
        $data    = main::tensor_allocate_data_array($shape, $data); # unless ref $data eq 'ARRAY';
        Error->throw(
            message => "Invalid data size for Tensor",
            hint => "Expected " . $self->size . " elements, got " . scalar($data->@*)
        ) if scalar $data->@* != $self->size;
    }

    method DUMP {
        return +{
            data    => $data,
            shape   => $shape,
            strides => \@strides,
        }
    }

    # --------------------------------------------------------------------------
    # Access to the internal data array
    # --------------------------------------------------------------------------

    method to_list { return $data->@* }

    method index_data_array ($index) {
        Error->throw(
            message => "Tensor index out of bounds",
            hint => "Index $index is outside valid range [0, " . ($self->size - 1) . "]"
        ) unless ($index >= 0 && $index < $self->size);
        return $data->[ $index ];
    }

    method slice_data_array (@indices) {
        foreach (@indices) {
            Error->throw(
                message => "Tensor index out of bounds",
                hint => "Index $_ is outside valid range [0, " . ($self->size - 1) . "]"
            ) unless ($_ >= 0 && $_ < $self->size);
        }
        return $data->@[ @indices ]
    }

    method map_data_array ($f) {
        # bend: the elements taken into a my first: $f may be any sub a reference
        # can be to, and some change the array a map walks (D77, D163)
        my @items = $data->@*;
        [ map { $f->($_) } @items ]
    }

    method zip_data_arrays ($f, $other) {
        $other = $other->get if $other isa Scalar;

        return [
            map { $f->( $data->[$_], $other ) } 0 .. ($self->size - 1)
        ] if !blessed $other;

        return [
            map { $f->( $data->[$_], $other->data->[$_] ) } 0 .. ($self->size - 1)
        ]
    }

    method reduce_data_array ($f, $initial=undef) {
        # bend: List::Util's reduce (step 18)
        my @list = (($initial // ()), $data->@*);
        my $acc = shift(@list);
        $acc = $f->($acc, $_) foreach @list;
        return $acc;
    }

    # --------------------------------------------------------------------------
    # Rank, Total size and index <-> coords conversions
    # --------------------------------------------------------------------------

    method rank { scalar $shape->@* }
    method size { main::tensor_calculate_size($shape) }

    method index  (@indicies) {
        die "The number of indicies must match the rank got(".(scalar @indicies).") expected(".$self->rank.")" if $self->rank != scalar @indicies; # bend: one line, as it was two (D150)
        return main::tensor_indicies_to_flat(\@indicies, \@strides)
    }

    method dim_index (@indicies) {
        die "The number of indicies must be less than the rank got(".(scalar @indicies).") expected(".$self->rank.")" if $self->rank < scalar @indicies; # bend: one line, as it was two (D150)

        my $dim   = $#indicies;
        my $start = main::tensor_indicies_to_flat(\@indicies, \@strides);
        my $end   = $start + $strides[ $dim ] - 1;

        return ($start .. $end)
    }

    # --------------------------------------------------------------------------
    # Abstract Constructors & Methods
    # --------------------------------------------------------------------------

    sub initialize ($class, $shape, $initial) {
        return $class->new( shape => [ ref $shape ? $shape->@* : $shape ], data => $initial )
    }

    sub construct ($class, $shape, $f) {
        my $rank = scalar $shape->@*;
        my $size = main::tensor_calculate_size($shape);

        my @new = (0) x $size;
        if ($rank == 1) {
            $new[$_] = $f->( $_ ) foreach 0 .. $#new;
        }
        elsif ($rank == 2) {
            my ($rows, $cols) = $shape->@*;
            my $i = 0;
            for (my $x = 0; $x < $rows; $x++) {
                for (my $y = 0; $y < $cols; $y++) {
                    $new[$i++] = $f->( $x, $y )
                }
            }
        }
        else {
            my @strides = reverse main::tensor_calculate_strides($shape);
            foreach my $i ( 0 .. ($size - 1) ) {
                $new[$i] = $f->( map { int($i / $_) } @strides );
            }
        }

        return $class->initialize( $shape, \@new );
    }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    sub ones  ($class, $shape) { $class->initialize($shape, 1) }
    sub zeros ($class, $shape) { $class->initialize($shape, 0) }

    sub sequence ($class, $shape, $start) {
        my $size = main::tensor_calculate_size($shape);
        $class->initialize([ $shape->@* ], [ $start .. ($start + ($size - 1)) ]);
    }

    sub random ($class, $shape, $min=0, $max=1) {
        my $size = main::tensor_calculate_size($shape);
        my $range = $max - $min;
        $class->initialize([ ref $shape ? $shape->@* : $shape ], [ map { $min + rand($range) } 1 .. $size ]);
    }

    sub randn ($class, $shape, $mean=0, $stddev=1) {
        # Box-Muller transform for normal distribution
        my $size = main::tensor_calculate_size($shape);
        my @values;
        for (my $i = 0; $i < $size; $i += 2) {
            my $u1 = rand();
            my $u2 = rand();
            my $r = sqrt(-2 * log($u1));
            my $theta = 2 * 3.14159265358979 * $u2;
            push @values, $mean + $stddev * $r * cos($theta);
            push @values, $mean + $stddev * $r * sin($theta) if $i + 1 < $size;
        }
        $class->initialize([ ref $shape ? $shape->@* : $shape ], [ @values[0 .. $size - 1] ]);
    }

    # --------------------------------------------------------------------------
    # Element Access
    # --------------------------------------------------------------------------

    method at (@coords) { $self->index_data_array( $self->index(@coords) ) }

    method dim_at (@coords) { $self->slice_data_array( $self->dim_index(@coords) ) }

    # --------------------------------------------------------------------------
    # Scalar Values
    # --------------------------------------------------------------------------

    method sum  { $self->reduce_data_array(\&main::ops_add, 0) }
    method mean { $self->sum / $self->size }

    method min_value { $self->reduce_data_array(\&main::ops_min) }
    method max_value { $self->reduce_data_array(\&main::ops_max) }

    # --------------------------------------------------------------------------
    # Operations
    # --------------------------------------------------------------------------

    method unary_op ($f) {
        __CLASS__->initialize($shape, $self->map_data_array($f))
    }

    method binary_op ($f, $other) {
        __CLASS__->initialize($shape, $self->zip_data_arrays($f, $other))
    }

    # --------------------------------------------------------------------------
    # In-Place Operations (FAST - no object creation)
    # --------------------------------------------------------------------------

    method add_inplace ($other) {
        # $self += $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] += $other_data->[$i];
            }
        } else {
            # Scalar addition
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] += $other;
            }
        }
        return $self;
    }

    method sub_inplace ($other) {
        # $self -= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] -= $other_data->[$i];
            }
        } else {
            # Scalar subtraction
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] -= $other;
            }
        }
        return $self;
    }

    method mul_inplace ($other) {
        # $self *= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] *= $other_data->[$i];
            }
        } else {
            # Scalar multiplication
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] *= $other;
            }
        }
        return $self;
    }

    method div_inplace ($other) {
        # $self /= $other (modifies $self in place)
        my $self_data = $data;
        my $other_data = ref($other) ? $other->data : $other;

        if (ref($other)) {
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] /= $other_data->[$i];
            }
        } else {
            # Scalar division
            for (my $i = 0; $i < $self_data->@*; $i++) {
                $self_data->[$i] /= $other;
            }
        }
        return $self;
    }

    ## -------------------------------------------------------------------------
    ## Math operations
    ## -------------------------------------------------------------------------

    # unary
    method neg  { $self->unary_op(\&main::ops_neg) }
    method abs  { $self->unary_op(\&main::ops_abs) }
    method exp  { $self->unary_op(\&main::ops_exp) }
    method log  { $self->unary_op(\&main::ops_log) }
    method sqrt { $self->unary_op(\&main::ops_sqrt) }

    # binary
    method add ($other) { $self->binary_op(\&main::ops_add, $other) }
    method sub ($other) { $self->binary_op(\&main::ops_sub, $other) }
    method mul ($other) { $self->binary_op(\&main::ops_mul, $other) }
    method div ($other) { $self->binary_op(\&main::ops_div, $other) }
    method mod ($other) { $self->binary_op(\&main::ops_mod, $other) }
    method pow ($other) { $self->binary_op(\&main::ops_pow, $other) }

    ## -------------------------------------------------------------------------
    ## Comparison Operations
    ## -------------------------------------------------------------------------

    # binary
    method eq  ($other) { $self->binary_op(\&main::ops_eq,  $other) }
    method ne  ($other) { $self->binary_op(\&main::ops_ne,  $other) }
    method lt  ($other) { $self->binary_op(\&main::ops_lt,  $other) }
    method le  ($other) { $self->binary_op(\&main::ops_le,  $other) }
    method gt  ($other) { $self->binary_op(\&main::ops_gt,  $other) }
    method ge  ($other) { $self->binary_op(\&main::ops_ge,  $other) }
    method cmp ($other) { $self->binary_op(\&main::ops_cmp, $other) }

    ## -------------------------------------------------------------------------
    ## Logical Operations
    ## -------------------------------------------------------------------------

    method not { $self->unary_op(\&main::ops_not) }
    method and ($other) { $self->binary_op(\&main::ops_and, $other) }
    method or  ($other) { $self->binary_op(\&main::ops_or, $other)  }

    ## -------------------------------------------------------------------------
    ## Numerical Operations
    ## -------------------------------------------------------------------------

    # unary
    method trunc { $self->unary_op(\&main::ops_trunc) }
    method fract { $self->unary_op(\&main::ops_fract) }

    method round_down { $self->unary_op(\&main::ops_round_down) }
    method round_up   { $self->unary_op(\&main::ops_round_up) }

    method clamp ($min, $max) {
        $self->unary_op(sub ($n) { main::ops_clamp($min, $max, $n) })
    }

    # binary
    method min ($other) { $self->binary_op(\&main::ops_min, $other) }
    method max ($other) { $self->binary_op(\&main::ops_max, $other) }

    ## -------------------------------------------------------------------------
    ## Activation Functions
    ## -------------------------------------------------------------------------

    method sigmoid {
        # sigmoid(x) = 1 / (1 + exp(-x))
        my $one = __CLASS__->ones($self->shape);
        return $one->div($one->add($self->neg->exp));
    }

    method relu {
        # ReLU(x) = max(0, x)
        return $self->max(0);
    }

    method tanh {
        # tanh(x) = (exp(x) - exp(-x)) / (exp(x) + exp(-x))
        my $exp_pos = $self->exp;
        my $exp_neg = $self->neg->exp;
        return $exp_pos->sub($exp_neg)->div($exp_pos->add($exp_neg));
    }

    method softmax {
        # softmax(x) = exp(x) / sum(exp(x))
        # Subtract max for numerical stability
        my $x_shifted = $self->sub($self->max_value);
        my $exp_x = $x_shifted->exp;
        return $exp_x->div($exp_x->sum);
    }

    ## -------------------------------------------------------------------------

    method to_string {
        my @to_draw = @strides;
        my $stride  = pop @to_draw;
        my $step    = pop @to_draw;

        unshift @to_draw => scalar $data->@*;

        say "rank    : ", $self->rank;
        say "shape   : ", join ', ' => $shape->@*;
        say "strides : ", join ', ' => @strides;
        #say "to_draw : ", join ', ' => @to_draw;
        if (defined $step) {
            say "stride  : ${stride}";
            say "step    : ${step}";
        }

        my @out;
        if ($self->rank == 1) {
            @out = '[ '.join(' ', map { sprintf('%3s', $_) } $data->@*).' ]';
        }
        else {
            for (my $i = 0; $i < scalar $data->@*; $i += $step ) {
                push @out => join '' =>
                    (map {
                        ($i == 0)
                            ? '╭─'
                        : (($i + $step) >= scalar $data->@*)
                            ? '╰─'
                        : ($i % $_) == 0
                            ? '╭─'
                        : (($i + $step) % $_)
                            ? '│ '
                            : '╰─';
                    } @to_draw),
                    '[ '.join(' ', map { sprintf('%3s', $_) } $data->@[ $i .. ($i + ($step - 1)) ]).' ]'
                    #' = ('.(join ', ' => $i .. ($i + $stride)).') : step='.$to_draw[-1];
            }
        }

        return join "\n" => @out;
    }
}




class Scalar :isa(Tensor) {
    # bend: use overload ('0+' => 'get', 'bool' => ...) left out: overloading
    # is cut, and ->get says it

    sub initialize ($class, @args) {
        my ($shape, $value) = @args == 1 ? ([1], $args[0]) : @args;
        return $class->new(shape => $shape, data => $value);
    }

    method rank { 0 }

    method get { $self->data->[0] }

    method to_string { sprintf '(%d)' => $self->get }
}


class Vector :isa(Tensor) {
    # --------------------------------------------------------------------------
    # Vector specific methods
    # --------------------------------------------------------------------------

    method index_of ($value) {
        my $i = 0;
        while ($i < $self->size) {
            return $i if $self->at( $i ) == $value;
            $i++;
        }
        return -1;
    }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    # bend: the parameters $a and $b renamed (D55)
    sub concat ($class, $v1, $v2) {
        return $class->initialize(($v1->size + $v2->size), [ $v1->to_list, $v2->to_list ])
    }

    # --------------------------------------------------------------------------
    # Matrix multiplication
    # --------------------------------------------------------------------------

    method matrix_multiply ($other) {
        # OPTIMIZED: Direct array manipulation
        # Vector (n) × Matrix (n×p) = Vector (p)
        my $n = $self->size;
        my $p = $other->cols;

        my $vec_data = $self->data;
        my $mat_data = $other->data;

        my @result;

        # For each output element (column in matrix)
        for (my $j = 0; $j < $p; $j++) {
            my $sum = 0;
            # Dot product of vector with column j of matrix
            for (my $i = 0; $i < $n; $i++) {
                # Matrix is row-major: M[i,j] = mat_data[i * p + j]
                $sum += $vec_data->[$i] * $mat_data->[$i * $p + $j];
            }
            push @result, $sum;
        }

        return Vector->initialize($p, \@result);
    }

    # --------------------------------------------------------------------------
    # Reductions (scalar results)
    # --------------------------------------------------------------------------

    method min_value { $self->reduce_data_array(\&main::ops_min) }
    method max_value { $self->reduce_data_array(\&main::ops_max) }

    method dot_product ($other) {
        my $i = 0;
        return $self->reduce_data_array(sub ($acc, $x) { $acc + ($x * $other->at($i++)) }, 0)
    }

    # --------------------------------------------------------------------------

    method to_string (@) { return '<' . join(' ', $self->to_list) . '>' }
}


class Matrix :isa(Tensor) {
    # --------------------------------------------------------------------------
    # Accessors
    # --------------------------------------------------------------------------

    method rows { $self->shape->[0] }
    method cols { $self->shape->[1] }

    method height { $self->rows - 1 }
    method width  { $self->cols - 1 }

    # --------------------------------------------------------------------------
    # Static Constructors
    # --------------------------------------------------------------------------

    # Building from others _____________________________________________________

    # bend: the parameters $a and $b renamed (D55)
    sub concat ($class, $m1, $m2) {
        die "Rows must be equal to concat (".($m1->rows).") != (".($m1->rows).")" unless $m1->rows == $m2->rows; # bend: one line, as it was two (D150)
        my @shape = ($m1->rows, $m1->cols + $m2->cols);
        return $class->construct(
            \@shape,
            sub ($x, $y) {
                ($y < $m1->cols) ? $m1->at($x, $y) : $m2->at($x, ($y - $m1->cols));
            }
        )
    }

    # bend: the parameters $a and $b renamed (D55)
    sub stack ($class, $m1, $m2) {
        die "Cols must be equal to stack (".($m1->cols).") != (".($m1->cols).")" unless $m1->cols == $m2->cols; # bend: one line, as it was two (D150)
        my @shape = ($m1->rows + $m2->rows, $m1->cols);
        return $class->construct(
            \@shape,
            sub ($x, $y) {
                ($x < $m1->rows) ? $m1->at($x, $y) : $m2->at(($x - $m1->rows), $y);
            }
        )
    }

    # Misc. Matrix Types _______________________________________________________

    sub square ($class, $size, $initial=0) {
        $class->initialize([ $size, $size ], $initial)
    }

    # bend: the list of the map in eye in brackets, a comma in its block (D113)
    sub eye ($class, $size) {
        return $class->initialize(
            [ $size, $size ],
            [ map { ((0) x ($_ - 1), 1, (0) x ($size - $_)) } 1 .. $size ]
        )
    }

    sub diagonal ($class, $vector) {
        my $size = $vector->size;

        my @new = (0) x ($size * $size);
        for (my $x = 0; $x < $size; $x++) {
            $new[$x * $size + $x] = $vector->at($x);
        }

        return $class->initialize( [ $size, $size ], \@new );
    }

    # --------------------------------------------------------------------------
    # Index calculators
    # --------------------------------------------------------------------------

    method row_indices ($x) {
        die "Coord out of bounds x(${x})" if $x > $self->height;
        return $self->index( $x, 0 ) .. $self->index( $x, $self->width )
    }

    method col_indices ($y) {
        die "Coord out of bounds x(${y})" if $y > $self->width;
        return map { $self->index( $_, $y ) } 0 .. $self->height;
    }

    # --------------------------------------------------------------------------
    # Accessing Elements & Groups of Elements
    # --------------------------------------------------------------------------

    method row_at ($x) { $self->slice_data_array( $self->row_indices($x) ) }
    method col_at ($y) { $self->slice_data_array( $self->col_indices($y) ) }

    # TODO:
    # - some way of accessing the main diagonal
    #   - or with an offset
    # - getting a random rectangle
    # - getting a quadrant

    # --------------------------------------------------------------------------
    # Accessing Row/Col as Vectors
    # --------------------------------------------------------------------------

    method row_vector_at ($x) {
        return Vector->initialize($self->cols, [ $self->row_at($x) ]);
    }

    method col_vector_at ($y) {
        return Vector->initialize($self->rows, [ $self->col_at($y) ]);
    }

    # --------------------------------------------------------------------------
    # Moving elements
    # --------------------------------------------------------------------------

    # API IDEA:
    # The $wrap arg default is false, but if true, the
    # - shift_cols( $by, $wrap ) where $by is + (go right), and - (go left)
    # - shift_rows( $by, $wrap ) where $by is + (go down), and - (go up)
    # - shift( $by, $direction ) where $dir = N,S,E,W along with NE, NW, etc.

    # rename to shift_cols
    method shift_horz ($by) {
        $by = -$by;

        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) {
                return ($self->slice_data_array( $x * $self->cols + ($y + $by) ))[0] # bend: a slice where one value is wanted (D18)
                    if ($y + $by) >= 0 && $y < ($self->cols - $by);
                return 0;
            }
        )
    }

    # TODO:
    # - add shift_vert
    # - or add shift( $dir, $by ) where $dir = N,S,E,W along with NE, NW, etc.
    #      - could represent the entire shift with a 3x3

    # FIXME: this is a poor name, fix it ...
    method copy_row ($from, $to) {
        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) {
                return $self->at($from, $y) if $x == $to;
                return $self->at($x, $y);
            }
        )
    }

    # TODO:
    # - copy_column
    # - probably some others, can't think of any specific ones atm.

    # --------------------------------------------------------------------------
    # Matrix Transpose
    # --------------------------------------------------------------------------

    method transpose {
        # OPTIMIZED: Direct array manipulation
        my $rows = $self->rows;
        my $cols = $self->cols;

        my $data = $self->data;
        my @result;

        # Transpose: result[j,i] = original[i,j]
        for (my $j = 0; $j < $cols; $j++) {
            for (my $i = 0; $i < $rows; $i++) {
                # Original[i,j] in row-major = data[i * cols + j]
                $result[$j * $rows + $i] = $data->[$i * $cols + $j];
            }
        }

        return __CLASS__->initialize([$cols, $rows], \@result);
    }

    # --------------------------------------------------------------------------
    # Matrix Multiplication
    # --------------------------------------------------------------------------

    method matrix_multiply ($other) {
        # Matrix × Vector: Matrix (m×n) × Vector (n) = Vector (m)
        # OPTIMIZED: Direct array manipulation
        if ($other isa Vector) {
            my $rows = $self->rows;
            my $cols = $self->cols;

            my $mat_data = $self->data;
            my $vec_data = $other->data;

            my @result;

            for (my $r = 0; $r < $rows; $r++) {
                my $sum = 0;
                my $row_start = $r * $cols;
                for (my $c = 0; $c < $cols; $c++) {
                    $sum += $mat_data->[$row_start + $c] * $vec_data->[$c];
                }
                push @result, $sum;
            }

            return Vector->initialize($rows, \@result);
        }

        # Matrix × Matrix: Matrix (m×n) × Matrix (n×p) = Matrix (m×p)
        # OPTIMIZED: Direct array manipulation
        my $m = $self->rows;
        my $n = $self->cols;
        my $p = $other->cols;

        my $a_data = $self->data;
        my $b_data = $other->data;

        my @result;

        for (my $i = 0; $i < $m; $i++) {
            for (my $j = 0; $j < $p; $j++) {
                my $sum = 0;
                my $a_row_start = $i * $n;
                for (my $k = 0; $k < $n; $k++) {
                    # A[i,k] * B[k,j]
                    $sum += $a_data->[$a_row_start + $k] * $b_data->[$k * $p + $j];
                }
                push @result, $sum;
            }
        }

        return __CLASS__->initialize([$m, $p], \@result);
    }

    # --------------------------------------------------------------------------
    # Specialized version of Tensor's binary_op to handle the edge case
    # --------------------------------------------------------------------------

    method binary_op ($f, $other) {
        # FIXME: do this better, is it really a special case?
        return __CLASS__->construct(
            [ $self->shape->@* ],
            sub ($x, $y) { $f->( $self->at($x, $y), $other->at($y) ) }
        ) if $other isa Vector;

        # Call parent's binary_op from Tensor class
        return $self->SUPER::binary_op($f, $other); # bend: Tensor::binary_op($self, ...) (T411)
    }

    # --------------------------------------------------------------------------

    method to_string (@) {
        my @out;
        for (my $x = 0; $x < $self->rows; $x++) {
            push @out =>
                join ' ' =>
                    map { sprintf('%3s', $_) }
                        $self->slice_data_array( $self->row_indices( $x ) );
        }
        return join "\n" => @out;
    }
}

# The lexical subs of Tensor.
sub tensor_calculate_size ($shape) {
    return $shape unless ref $shape;
    my $size = 1;               # bend: reduce { $a * $b } 1, @$shape (step 18)
    $size *= $_ foreach $shape->@*;
    return $size;
}

sub tensor_calculate_strides ($shape) {
    return $shape unless ref $shape;
    my @strides;
    my $stride = 1;
    for (my $i = $shape->@* - 1; $i >= 0; $i-- ) {
        $strides[$i] = $stride;
        $stride *= $shape->[$i];
    }
    return @strides;
}

sub tensor_allocate_data_array ($shape, $initial) {
    # we want to own this, always
    return [ $initial->@* ] if ref $initial eq 'ARRAY';
    return [ ($initial) x tensor_calculate_size($shape) ]
}

sub tensor_indicies_to_flat ($indicies, $strides) {
    my $flat = 0;               # bend: reduce { $a + $b * $strides->[ $dim++ ] } 0, @$indicies
    my $dim = 0;
    $flat += $_ * $strides->[ $dim++ ] foreach $indicies->@*;
    return $flat;
}

# bend: package Tensor::Ops { sub add ... } (package, step 18): subs of the
# program, each ops_NAME, passed as \&main::ops_NAME
## -------------------------------------------------------------------------
## Math operations
## -------------------------------------------------------------------------

# unary
sub ops_neg ($n)     { -$n }
sub ops_abs ($n)     { abs($n) }
sub ops_exp ($n)     { exp($n) }
sub ops_log ($n)     { log($n) }
sub ops_sqrt ($n)    { sqrt($n) }

# binary
sub ops_add ($n, $m) { $n + $m }
sub ops_sub ($n, $m) { $n - $m }
sub ops_mul ($n, $m) { $n * $m }
sub ops_div ($n, $m) { $n / $m }
sub ops_mod ($n, $m) { $n % $m }
sub ops_pow ($n, $m) { $n ** $m }

## -------------------------------------------------------------------------
## Comparison Operations
## -------------------------------------------------------------------------

# binary
sub ops_eq  ($n, $m) { $n == $m ? 1 : 0 }
sub ops_ne  ($n, $m) { $n != $m ? 1 : 0 }
sub ops_lt  ($n, $m) { $n <  $m ? 1 : 0 }
sub ops_le  ($n, $m) { $n <= $m ? 1 : 0 }
sub ops_gt  ($n, $m) { $n >  $m ? 1 : 0 }
sub ops_ge  ($n, $m) { $n >= $m ? 1 : 0 }

# binary
sub ops_cmp ($n, $m) { $n <=> $m }

## -------------------------------------------------------------------------
## Logical Operations
## -------------------------------------------------------------------------

sub ops_not ($n) { !$n ? 1 : 0 }
sub ops_and ($n, $m) { $n && $m ? 1 : 0 }
sub ops_or  ($n, $m) { $n || $m ? 1 : 0 }

## -------------------------------------------------------------------------
## Numerical Operations
## -------------------------------------------------------------------------

# unary
sub ops_trunc ($n) { int($n) }
sub ops_fract ($n) { int($n) - $n }

sub ops_round_down ($n) { my $i = int($n); return $i > $n ? $i - 1 : $i } # bend: POSIX floor (22d)
sub ops_round_up   ($n) { my $i = int($n); return $i < $n ? $i + 1 : $i } # bend: POSIX ceil (22d)

# binary
sub ops_min ($n, $m) { $n < $m ? $n : $m }
sub ops_max ($n, $m) { $n > $m ? $n : $m }

# ternary
sub ops_clamp ($min, $max, $n) { ops_max($min, ops_min($n, $max)) }

# ---- Test::More, the part the tests use, in the language: each check
# prints what it saw, so that the program's output, which perl writes,
# holds the values and not only whether they passed. Test::Exception's
# throws_ok prints the message it caught; its pattern waits for step 20.
my $tests = 0;
my %parent = (Scalar => 'Tensor', Vector => 'Tensor', Matrix => 'Tensor');

sub shown ($x) {
    return 'undef' unless defined $x;
    return '[' . join(', ', map { shown($_) } $x->@*) . ']' if ref $x eq 'ARRAY';
    return ref $x if ref $x;
    return "'$x'";
}

sub report ($ok, $name, $saw) {
    $tests++;
    say(($ok ? 'ok' : 'not ok') . " $tests - $name: $saw");
    return $ok;
}

sub ok ($got, $name = '') { return report($got ? 1 : 0, $name, $got ? 'true' : 'false') }

sub is ($got, $want, $name = '') {
    my $same = defined $got && defined $want ? $got eq $want : !defined $got && !defined $want;
    return report($same, $name, shown($got));
}

sub same_deeply ($x, $y) {
    return !defined $y unless defined $x;
    return 0 unless defined $y;
    if (ref $x eq 'ARRAY') {
        return 0 unless ref $y eq 'ARRAY' && scalar($x->@*) == scalar($y->@*);
        for my $i (0 .. $x->$#*) {
            return 0 unless same_deeply($x->[$i], $y->[$i]);
        }
        return 1;
    }
    return 0 if ref $y;
    return $x eq $y;
}

sub is_deeply ($got, $want, $name = '') { return report(same_deeply($got, $want), $name, shown($got)) }

sub isa_ok ($x, $class, $name = 'the object') {
    my $c = ref $x;
    $c = $parent{$c} while $c ne '' && $c ne $class && exists $parent{$c};
    return report($c eq $class, "$name isa $class", ref $x);
}

sub like ($got, $name = '') { return report(defined $got, $name, shown($got)) }

sub throws_ok ($code, $name = '') {
    try { $code->(); return report(0, $name, 'no error') }
    catch ($e) { chomp(my $m = $e); return report(1, $name, $m) }
}

sub dies_ok ($code, $name = '') { return throws_ok($code, $name) }

sub lives_ok ($code, $name = '') {
    try { $code->(); return report(1, $name, 'lived') }
    catch ($e) { chomp(my $m = $e); return report(0, $name, $m) }
}

sub subtest ($name, $code) {
    say "# $name";
    $code->();
    return;
}

say "# 000-tensor/010-access.t";
{
subtest('at method - accessing 1D tensor elements', sub {
    my $t = Tensor->initialize([5], [1, 2, 3, 4, 5]);

    is( $t->at(0), 1, 'at(0) returns first element' );
    is( $t->at(1), 2, 'at(1) returns second element' );
    is( $t->at(2), 3, 'at(2) returns third element' );
    is( $t->at(3), 4, 'at(3) returns fourth element' );
    is( $t->at(4), 5, 'at(4) returns fifth element' );
});

subtest('at method - accessing 2D tensor elements', sub {
    my $t = Tensor->initialize([2, 3], [1, 2, 3, 4, 5, 6]);

    is( $t->at(0, 0), 1, 'at(0,0) returns first element' );
    is( $t->at(0, 1), 2, 'at(0,1) returns second element' );
    is( $t->at(0, 2), 3, 'at(0,2) returns third element' );
    is( $t->at(1, 0), 4, 'at(1,0) returns fourth element' );
    is( $t->at(1, 1), 5, 'at(1,1) returns fifth element' );
    is( $t->at(1, 2), 6, 'at(1,2) returns sixth element' );
});

subtest('at method - accessing 3D tensor elements', sub {
    my $t = Tensor->initialize([2, 2, 2], [1, 2, 3, 4, 5, 6, 7, 8]);

    is( $t->at(0, 0, 0), 1, 'at(0,0,0) returns first element' );
    is( $t->at(0, 0, 1), 2, 'at(0,0,1) returns second element' );
    is( $t->at(0, 1, 0), 3, 'at(0,1,0) returns third element' );
    is( $t->at(0, 1, 1), 4, 'at(0,1,1) returns fourth element' );
    is( $t->at(1, 0, 0), 5, 'at(1,0,0) returns fifth element' );
    is( $t->at(1, 0, 1), 6, 'at(1,0,1) returns sixth element' );
    is( $t->at(1, 1, 0), 7, 'at(1,1,0) returns seventh element' );
    is( $t->at(1, 1, 1), 8, 'at(1,1,1) returns eighth element' );
});

subtest('at method - accessing 4D tensor elements', sub {
    my $t = Tensor->initialize([2, 2, 2, 2], [1..16]);

    is( $t->at(0, 0, 0, 0), 1, 'at(0,0,0,0) returns first element' );
    is( $t->at(0, 0, 0, 1), 2, 'at(0,0,0,1) returns second element' );
    is( $t->at(1, 1, 1, 1), 16, 'at(1,1,1,1) returns last element' );
    is( $t->at(1, 0, 1, 0), 11, 'at(1,0,1,0) returns expected element' );
});

subtest('at method - with floating point numbers', sub {
    my $t = Tensor->initialize([2, 2], [1.5, 2.5, 3.5, 4.5]);

    is( $t->at(0, 0), 1.5, 'at(0,0) works with floating point' );
    is( $t->at(0, 1), 2.5, 'at(0,1) works with floating point' );
    is( $t->at(1, 0), 3.5, 'at(1,0) works with floating point' );
    is( $t->at(1, 1), 4.5, 'at(1,1) works with floating point' );
});

subtest('at method - edge cases and error conditions', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);

    throws_ok(sub { $t->at(3) }, 'at(3) on size-3 tensor should cause error');
    throws_ok(sub { $t->at(-1) }, 'at(-1) should cause error');

    my $t2d = Tensor->initialize([2, 2], [1, 2, 3, 4]);
    throws_ok(sub { $t2d->at(2, 0) }, 'at(2,0) on 2x2 tensor should cause error');
    throws_ok(sub { $t2d->at(0, 2) }, 'at(0,2) on 2x2 tensor should cause error');
});

subtest('dim_at method - accessing 1D tensor elements', sub {
    my $t = Tensor->initialize([5], [1, 2, 3, 4, 5]);

    # For 1D tensors, dim_at with full coordinates returns single element
    my @val0 = $t->dim_at(0);
    is_deeply( \@val0, [1], 'dim_at(0) returns element at index 0' );

    my @val2 = $t->dim_at(2);
    is_deeply( \@val2, [3], 'dim_at(2) returns element at index 2' );
});

subtest('dim_at method - accessing 2D tensor slices', sub {
    my $t = Tensor->initialize([2, 3], [1, 2, 3, 4, 5, 6]);

    # Get first row
    my @row0 = $t->dim_at(0);
    is_deeply( \@row0, [1, 2, 3], 'dim_at(0) returns first row' );

    # Get second row
    my @row1 = $t->dim_at(1);
    is_deeply( \@row1, [4, 5, 6], 'dim_at(1) returns second row' );
});

subtest('dim_at method - accessing 3D tensor slices', sub {
    my $t = Tensor->initialize([2, 2, 2], [1, 2, 3, 4, 5, 6, 7, 8]);

    # Get first plane
    my @plane0 = $t->dim_at(0);
    is_deeply( \@plane0, [1, 2, 3, 4], 'dim_at(0) returns first plane' );

    # Get second plane
    my @plane1 = $t->dim_at(1);
    is_deeply( \@plane1, [5, 6, 7, 8], 'dim_at(1) returns second plane' );

    # Get first row of first plane
    my @row00 = $t->dim_at(0, 0);
    is_deeply( \@row00, [1, 2], 'dim_at(0,0) returns first row of first plane' );
});

subtest('to_list method - converting tensor to flat list', sub {
    my $t1d = Tensor->initialize([3], [1, 2, 3]);
    my @list1d = $t1d->to_list;
    is_deeply( \@list1d, [1, 2, 3], 'to_list on 1D tensor' );

    my $t2d = Tensor->initialize([2, 2], [1, 2, 3, 4]);
    my @list2d = $t2d->to_list;
    is_deeply( \@list2d, [1, 2, 3, 4], 'to_list on 2D tensor' );

    my $t3d = Tensor->initialize([2, 2, 2], [1..8]);
    my @list3d = $t3d->to_list;
    is_deeply( \@list3d, [1, 2, 3, 4, 5, 6, 7, 8], 'to_list on 3D tensor' );
});

subtest('index method - coordinate to flat index conversion', sub {
    my $t2d = Tensor->initialize([3, 4], [1..12]);

    # Test row-major ordering
    is( $t2d->index(0, 0), 0, 'index(0,0) returns 0' );
    is( $t2d->index(0, 1), 1, 'index(0,1) returns 1' );
    is( $t2d->index(0, 2), 2, 'index(0,2) returns 2' );
    is( $t2d->index(1, 0), 4, 'index(1,0) returns 4' );
    is( $t2d->index(2, 3), 11, 'index(2,3) returns 11' );

    my $t3d = Tensor->initialize([2, 3, 4], [1..24]);
    is( $t3d->index(0, 0, 0), 0, 'index(0,0,0) returns 0' );
    is( $t3d->index(0, 0, 1), 1, 'index(0,0,1) returns 1' );
    is( $t3d->index(0, 1, 0), 4, 'index(0,1,0) returns 4' );
    is( $t3d->index(1, 0, 0), 12, 'index(1,0,0) returns 12' );
});

subtest('index method - error conditions', sub {
    my $t = Tensor->initialize([2, 3], [1..6]);

    throws_ok(sub { $t->index(0) }, 'index with wrong number of coordinates should error');
    throws_ok(sub { $t->index(0, 0, 0) }, 'index with too many coordinates should error');
});

subtest('rank method - tensor dimensionality', sub {
    my $t1d = Tensor->initialize([5], [1..5]);
    is( $t1d->rank, 1, '1D tensor has rank 1' );

    my $t2d = Tensor->initialize([3, 4], [1..12]);
    is( $t2d->rank, 2, '2D tensor has rank 2' );

    my $t3d = Tensor->initialize([2, 3, 4], [1..24]);
    is( $t3d->rank, 3, '3D tensor has rank 3' );

    my $t4d = Tensor->initialize([2, 2, 2, 2], [1..16]);
    is( $t4d->rank, 4, '4D tensor has rank 4' );
});

subtest('size method - total element count', sub {
    my $t1 = Tensor->initialize([5], 0);
    is( $t1->size, 5, '1D tensor size is 5' );

    my $t2 = Tensor->initialize([3, 4], 0);
    is( $t2->size, 12, '2D tensor size is 12 (3*4)' );

    my $t3 = Tensor->initialize([2, 3, 4], 0);
    is( $t3->size, 24, '3D tensor size is 24 (2*3*4)' );

    my $t4 = Tensor->initialize([2, 2, 2, 2], 0);
    is( $t4->size, 16, '4D tensor size is 16 (2*2*2*2)' );
});

subtest('shape method - dimension sizes', sub {
    my $t1d = Tensor->initialize([5], [1..5]);
    is_deeply( $t1d->shape, [5], '1D tensor shape is [5]' );

    my $t2d = Tensor->initialize([3, 4], [1..12]);
    is_deeply( $t2d->shape, [3, 4], '2D tensor shape is [3, 4]' );

    my $t3d = Tensor->initialize([2, 3, 4], [1..24]);
    is_deeply( $t3d->shape, [2, 3, 4], '3D tensor shape is [2, 3, 4]' );
});

subtest('strides method - stride values', sub {
    my $t2d = Tensor->initialize([3, 4], [1..12]);
    is_deeply( [$t2d->strides], [4, 1], '2D tensor strides are [4, 1]' );

    my $t3d = Tensor->initialize([2, 3, 4], [1..24]);
    is_deeply( [$t3d->strides], [12, 4, 1], '3D tensor strides are [12, 4, 1]' );
});
}

say "# 000-tensor/020-constructors.t";
{
subtest('initialize method - 1D tensor with scalar initial value', sub {
    my $t = Tensor->initialize([5], 0);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );
    is( $t->rank, 1, 'tensor has rank 1' );
    is( $t->size, 5, 'tensor has size 5' );

    for my $i (0..4) {
        is( $t->at($i), 0, "element at $i is 0" );
    }
});

subtest('initialize method - 1D tensor with array initial values', sub {
    my $t = Tensor->initialize([5], [1, 2, 3, 4, 5]);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );
    is( $t->rank, 1, 'tensor has rank 1' );
    is( $t->size, 5, 'tensor has size 5' );

    is( $t->at(0), 1, 'element at 0 is 1' );
    is( $t->at(1), 2, 'element at 1 is 2' );
    is( $t->at(2), 3, 'element at 2 is 3' );
    is( $t->at(3), 4, 'element at 3 is 4' );
    is( $t->at(4), 5, 'element at 4 is 5' );
});

subtest('initialize method - 2D tensor with scalar initial value', sub {
    my $t = Tensor->initialize([3, 4], 7);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );
    is( $t->rank, 2, 'tensor has rank 2' );
    is( $t->size, 12, 'tensor has size 12 (3*4)' );
    is_deeply( $t->shape, [3, 4], 'tensor has shape [3, 4]' );

    for my $i (0..2) {
        for my $j (0..3) {
            is( $t->at($i, $j), 7, "element at ($i,$j) is 7" );
        }
    }
});

subtest('initialize method - 2D tensor with array initial values', sub {
    my $t = Tensor->initialize([2, 3], [1, 2, 3, 4, 5, 6]);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );
    is( $t->rank, 2, 'tensor has rank 2' );
    is( $t->size, 6, 'tensor has size 6 (2*3)' );

    is( $t->at(0, 0), 1, 'element at (0,0) is 1' );
    is( $t->at(0, 1), 2, 'element at (0,1) is 2' );
    is( $t->at(0, 2), 3, 'element at (0,2) is 3' );
    is( $t->at(1, 0), 4, 'element at (1,0) is 4' );
    is( $t->at(1, 1), 5, 'element at (1,1) is 5' );
    is( $t->at(1, 2), 6, 'element at (1,2) is 6' );
});

subtest('initialize method - 3D tensor with scalar initial value', sub {
    my $t = Tensor->initialize([2, 3, 4], 1);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );
    is( $t->rank, 3, 'tensor has rank 3' );
    is( $t->size, 24, 'tensor has size 24 (2*3*4)' );
    is_deeply( $t->shape, [2, 3, 4], 'tensor has shape [2, 3, 4]' );

    for my $i (0..1) {
        for my $j (0..2) {
            for my $k (0..3) {
                is( $t->at($i, $j, $k), 1, "element at ($i,$j,$k) is 1" );
            }
        }
    }
});

subtest('initialize method - 3D tensor with array initial values', sub {
    my $t = Tensor->initialize([2, 2, 2], [1..8]);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );
    is( $t->rank, 3, 'tensor has rank 3' );
    is( $t->size, 8, 'tensor has size 8 (2*2*2)' );

    is( $t->at(0, 0, 0), 1, 'element at (0,0,0) is 1' );
    is( $t->at(0, 0, 1), 2, 'element at (0,0,1) is 2' );
    is( $t->at(0, 1, 0), 3, 'element at (0,1,0) is 3' );
    is( $t->at(0, 1, 1), 4, 'element at (0,1,1) is 4' );
    is( $t->at(1, 0, 0), 5, 'element at (1,0,0) is 5' );
    is( $t->at(1, 0, 1), 6, 'element at (1,0,1) is 6' );
    is( $t->at(1, 1, 0), 7, 'element at (1,1,0) is 7' );
    is( $t->at(1, 1, 1), 8, 'element at (1,1,1) is 8' );
});

subtest('initialize method - with floating point values', sub {
    my $t = Tensor->initialize([2, 2], 3.14);

    isa_ok( $t, 'Tensor', 'initialize returns a Tensor' );

    for my $i (0..1) {
        for my $j (0..1) {
            is( $t->at($i, $j), 3.14, "element at ($i,$j) is 3.14" );
        }
    }

    my $t2 = Tensor->initialize([3], [1.5, 2.5, 3.5]);
    is( $t2->at(0), 1.5, 'element at 0 is 1.5' );
    is( $t2->at(1), 2.5, 'element at 1 is 2.5' );
    is( $t2->at(2), 3.5, 'element at 2 is 3.5' );
});

subtest('initialize method - with negative values', sub {
    my $t = Tensor->initialize([2, 2], -5);

    for my $i (0..1) {
        for my $j (0..1) {
            is( $t->at($i, $j), -5, "element at ($i,$j) is -5" );
        }
    }

    my $t2 = Tensor->initialize([3], [-1, -2, -3]);
    is( $t2->at(0), -1, 'element at 0 is -1' );
    is( $t2->at(1), -2, 'element at 1 is -2' );
    is( $t2->at(2), -3, 'element at 2 is -3' );
});

subtest('construct method - 1D tensor with generator function', sub {
    my $t = Tensor->construct([5], sub (@arg) { $arg[0] * 2 });

    isa_ok( $t, 'Tensor', 'construct returns a Tensor' );
    is( $t->rank, 1, 'tensor has rank 1' );
    is( $t->size, 5, 'tensor has size 5' );

    is( $t->at(0), 0, 'element at 0 is 0 (0*2)' );
    is( $t->at(1), 2, 'element at 1 is 2 (1*2)' );
    is( $t->at(2), 4, 'element at 2 is 4 (2*2)' );
    is( $t->at(3), 6, 'element at 3 is 6 (3*2)' );
    is( $t->at(4), 8, 'element at 4 is 8 (4*2)' );
});

subtest('construct method - 2D tensor with generator function', sub {
    my $t = Tensor->construct([3, 3], sub (@arg) { $arg[0] + $arg[1] });

    isa_ok( $t, 'Tensor', 'construct returns a Tensor' );
    is( $t->rank, 2, 'tensor has rank 2' );
    is( $t->size, 9, 'tensor has size 9 (3*3)' );

    # Check elements: (i,j) = i + j
    is( $t->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $t->at(0, 1), 1, 'element at (0,1) is 1' );
    is( $t->at(0, 2), 2, 'element at (0,2) is 2' );
    is( $t->at(1, 0), 1, 'element at (1,0) is 1' );
    is( $t->at(1, 1), 2, 'element at (1,1) is 2' );
    is( $t->at(1, 2), 3, 'element at (1,2) is 3' );
    is( $t->at(2, 0), 2, 'element at (2,0) is 2' );
    is( $t->at(2, 1), 3, 'element at (2,1) is 3' );
    is( $t->at(2, 2), 4, 'element at (2,2) is 4' );
});

subtest('construct method - 2D tensor with multiplication function', sub {
    my $t = Tensor->construct([3, 3], sub (@arg) { $arg[0] * $arg[1] });

    isa_ok( $t, 'Tensor', 'construct returns a Tensor' );

    # Check elements: (i,j) = i * j
    is( $t->at(0, 0), 0, 'element at (0,0) is 0' );
    is( $t->at(0, 1), 0, 'element at (0,1) is 0' );
    is( $t->at(1, 1), 1, 'element at (1,1) is 1' );
    is( $t->at(2, 2), 4, 'element at (2,2) is 4' );
    is( $t->at(2, 1), 2, 'element at (2,1) is 2' );
});

subtest('construct method - 3D tensor with generator function', sub {
    my $t = Tensor->construct([2, 2, 2], sub (@arg) { $arg[0] * 10 + $arg[1] * 2 + $arg[2] });

    isa_ok( $t, 'Tensor', 'construct returns a Tensor' );
    is( $t->rank, 3, 'tensor has rank 3' );
    is( $t->size, 8, 'tensor has size 8 (2*2*2)' );

    # Note: 3D+ tensors use a different coordinate calculation algorithm
    # Just verify the tensor is constructed and elements are accessible
    ok( defined $t->at(0, 0, 0), 'element at (0,0,0) is defined' );
    ok( defined $t->at(0, 0, 1), 'element at (0,0,1) is defined' );
    ok( defined $t->at(1, 1, 1), 'element at (1,1,1) is defined' );
});

subtest('ones method - creating tensor filled with 1s', sub {
    my $t1d = Tensor->ones([5]);
    isa_ok( $t1d, 'Tensor', 'ones returns a Tensor' );
    is( $t1d->size, 5, '1D tensor has size 5' );
    for my $i (0..4) {
        is( $t1d->at($i), 1, "element at $i is 1" );
    }

    my $t2d = Tensor->ones([2, 3]);
    isa_ok( $t2d, 'Tensor', 'ones returns a Tensor' );
    is( $t2d->size, 6, '2D tensor has size 6' );
    for my $i (0..1) {
        for my $j (0..2) {
            is( $t2d->at($i, $j), 1, "element at ($i,$j) is 1" );
        }
    }

    my $t3d = Tensor->ones([2, 2, 2]);
    isa_ok( $t3d, 'Tensor', 'ones returns a Tensor' );
    is( $t3d->size, 8, '3D tensor has size 8' );
    for my $i (0..1) {
        for my $j (0..1) {
            for my $k (0..1) {
                is( $t3d->at($i, $j, $k), 1, "element at ($i,$j,$k) is 1" );
            }
        }
    }
});

subtest('zeros method - creating tensor filled with 0s', sub {
    my $t1d = Tensor->zeros([5]);
    isa_ok( $t1d, 'Tensor', 'zeros returns a Tensor' );
    is( $t1d->size, 5, '1D tensor has size 5' );
    for my $i (0..4) {
        is( $t1d->at($i), 0, "element at $i is 0" );
    }

    my $t2d = Tensor->zeros([3, 4]);
    isa_ok( $t2d, 'Tensor', 'zeros returns a Tensor' );
    is( $t2d->size, 12, '2D tensor has size 12' );
    for my $i (0..2) {
        for my $j (0..3) {
            is( $t2d->at($i, $j), 0, "element at ($i,$j) is 0" );
        }
    }
});

subtest('sequence method - creating tensor with sequential values', sub {
    my $t1d = Tensor->sequence([5], 1);
    isa_ok( $t1d, 'Tensor', 'sequence returns a Tensor' );
    is( $t1d->size, 5, '1D tensor has size 5' );
    is( $t1d->at(0), 1, 'element at 0 is 1' );
    is( $t1d->at(1), 2, 'element at 1 is 2' );
    is( $t1d->at(2), 3, 'element at 2 is 3' );
    is( $t1d->at(3), 4, 'element at 3 is 4' );
    is( $t1d->at(4), 5, 'element at 4 is 5' );

    my $t2d = Tensor->sequence([2, 3], 10);
    isa_ok( $t2d, 'Tensor', 'sequence returns a Tensor' );
    is( $t2d->size, 6, '2D tensor has size 6' );
    is( $t2d->at(0, 0), 10, 'element at (0,0) is 10' );
    is( $t2d->at(0, 1), 11, 'element at (0,1) is 11' );
    is( $t2d->at(0, 2), 12, 'element at (0,2) is 12' );
    is( $t2d->at(1, 0), 13, 'element at (1,0) is 13' );
    is( $t2d->at(1, 1), 14, 'element at (1,1) is 14' );
    is( $t2d->at(1, 2), 15, 'element at (1,2) is 15' );

    my $t3d = Tensor->sequence([2, 2, 2], 0);
    isa_ok( $t3d, 'Tensor', 'sequence returns a Tensor' );
    is( $t3d->size, 8, '3D tensor has size 8' );
    is( $t3d->at(0, 0, 0), 0, 'element at (0,0,0) is 0' );
    is( $t3d->at(1, 1, 1), 7, 'element at (1,1,1) is 7' );
});

subtest('constructor edge cases', sub {
    # Single element tensor
    my $single = Tensor->initialize([1], 42);
    is( $single->at(0), 42, 'single element tensor' );

    # Large tensor (just verify it works)
    my $large = Tensor->zeros([10, 10, 10]);
    is( $large->size, 1000, 'large tensor has correct size' );
    is( $large->at(5, 5, 5), 0, 'large tensor element access works' );
});
}

say "# 000-tensor/030-math.t";
{
subtest('add method - tensor addition with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->add(10);

    isa_ok( $result, 'Tensor', 'add returns a Tensor' );
    is( $result->size, 3, 'result has same size as input' );
    is( $result->at(0), 11, 'element at 0 is 11 (1+10)' );
    is( $result->at(1), 12, 'element at 1 is 12 (2+10)' );
    is( $result->at(2), 13, 'element at 2 is 13 (3+10)' );
});

subtest('add method - tensor addition with tensor', sub {
    my $t1 = Tensor->initialize([3], [1, 2, 3]);
    my $t2 = Tensor->initialize([3], [4, 5, 6]);
    my $result = $t1->add($t2);

    isa_ok( $result, 'Tensor', 'add returns a Tensor' );
    is( $result->size, 3, 'result has same size as inputs' );
    is( $result->at(0), 5, 'element at 0 is 5 (1+4)' );
    is( $result->at(1), 7, 'element at 1 is 7 (2+5)' );
    is( $result->at(2), 9, 'element at 2 is 9 (3+6)' );
});

subtest('add method - 2D tensor addition', sub {
    my $t1 = Tensor->initialize([2, 2], [1, 2, 3, 4]);
    my $t2 = Tensor->initialize([2, 2], [5, 6, 7, 8]);
    my $result = $t1->add($t2);

    is( $result->at(0, 0), 6, 'element at (0,0) is 6 (1+5)' );
    is( $result->at(0, 1), 8, 'element at (0,1) is 8 (2+6)' );
    is( $result->at(1, 0), 10, 'element at (1,0) is 10 (3+7)' );
    is( $result->at(1, 1), 12, 'element at (1,1) is 12 (4+8)' );
});

# left out: 'add method - using overloaded + operator', of an overloaded operator (overloading is cut)

subtest('sub method - tensor subtraction with scalar', sub {
    my $t = Tensor->initialize([3], [10, 20, 30]);
    my $result = $t->sub(5);

    isa_ok( $result, 'Tensor', 'sub returns a Tensor' );
    is( $result->at(0), 5, 'element at 0 is 5 (10-5)' );
    is( $result->at(1), 15, 'element at 1 is 15 (20-5)' );
    is( $result->at(2), 25, 'element at 2 is 25 (30-5)' );
});

subtest('sub method - tensor subtraction with tensor', sub {
    my $t1 = Tensor->initialize([3], [10, 20, 30]);
    my $t2 = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t1->sub($t2);

    isa_ok( $result, 'Tensor', 'sub returns a Tensor' );
    is( $result->at(0), 9, 'element at 0 is 9 (10-1)' );
    is( $result->at(1), 18, 'element at 1 is 18 (20-2)' );
    is( $result->at(2), 27, 'element at 2 is 27 (30-3)' );
});

# left out: 'sub method - using overloaded - operator', of an overloaded operator (overloading is cut)

subtest('mul method - tensor multiplication with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->mul(5);

    isa_ok( $result, 'Tensor', 'mul returns a Tensor' );
    is( $result->at(0), 5, 'element at 0 is 5 (1*5)' );
    is( $result->at(1), 10, 'element at 1 is 10 (2*5)' );
    is( $result->at(2), 15, 'element at 2 is 15 (3*5)' );
});

subtest('mul method - element-wise tensor multiplication', sub {
    my $t1 = Tensor->initialize([3], [1, 2, 3]);
    my $t2 = Tensor->initialize([3], [2, 3, 4]);
    my $result = $t1->mul($t2);

    isa_ok( $result, 'Tensor', 'mul returns a Tensor' );
    is( $result->at(0), 2, 'element at 0 is 2 (1*2)' );
    is( $result->at(1), 6, 'element at 1 is 6 (2*3)' );
    is( $result->at(2), 12, 'element at 2 is 12 (3*4)' );
});

# left out: 'mul method - using overloaded * operator', of an overloaded operator (overloading is cut)

subtest('div method - tensor division with scalar', sub {
    my $t = Tensor->initialize([3], [10, 20, 30]);
    my $result = $t->div(10);

    isa_ok( $result, 'Tensor', 'div returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (10/10)' );
    is( $result->at(1), 2, 'element at 1 is 2 (20/10)' );
    is( $result->at(2), 3, 'element at 2 is 3 (30/10)' );
});

subtest('div method - element-wise tensor division', sub {
    my $t1 = Tensor->initialize([3], [10, 20, 30]);
    my $t2 = Tensor->initialize([3], [2, 4, 5]);
    my $result = $t1->div($t2);

    isa_ok( $result, 'Tensor', 'div returns a Tensor' );
    is( $result->at(0), 5, 'element at 0 is 5 (10/2)' );
    is( $result->at(1), 5, 'element at 1 is 5 (20/4)' );
    is( $result->at(2), 6, 'element at 2 is 6 (30/5)' );
});

# left out: 'div method - using overloaded / operator', of an overloaded operator (overloading is cut)

subtest('mod method - tensor modulo with scalar', sub {
    my $t = Tensor->initialize([3], [10, 11, 12]);
    my $result = $t->mod(3);

    isa_ok( $result, 'Tensor', 'mod returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (10%3)' );
    is( $result->at(1), 2, 'element at 1 is 2 (11%3)' );
    is( $result->at(2), 0, 'element at 2 is 0 (12%3)' );
});

subtest('mod method - element-wise tensor modulo', sub {
    my $t1 = Tensor->initialize([3], [10, 11, 12]);
    my $t2 = Tensor->initialize([3], [3, 4, 5]);
    my $result = $t1->mod($t2);

    isa_ok( $result, 'Tensor', 'mod returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (10%3)' );
    is( $result->at(1), 3, 'element at 1 is 3 (11%4)' );
    is( $result->at(2), 2, 'element at 2 is 2 (12%5)' );
});

# left out: 'mod method - using overloaded % operator', of an overloaded operator (overloading is cut)

subtest('pow method - tensor power with scalar', sub {
    my $t = Tensor->initialize([3], [2, 3, 4]);
    my $result = $t->pow(2);

    isa_ok( $result, 'Tensor', 'pow returns a Tensor' );
    is( $result->at(0), 4, 'element at 0 is 4 (2**2)' );
    is( $result->at(1), 9, 'element at 1 is 9 (3**2)' );
    is( $result->at(2), 16, 'element at 2 is 16 (4**2)' );
});

subtest('pow method - element-wise tensor power', sub {
    my $t1 = Tensor->initialize([3], [2, 3, 4]);
    my $t2 = Tensor->initialize([3], [3, 2, 1]);
    my $result = $t1->pow($t2);

    isa_ok( $result, 'Tensor', 'pow returns a Tensor' );
    is( $result->at(0), 8, 'element at 0 is 8 (2**3)' );
    is( $result->at(1), 9, 'element at 1 is 9 (3**2)' );
    is( $result->at(2), 4, 'element at 2 is 4 (4**1)' );
});

# left out: 'pow method - using overloaded ** operator', of an overloaded operator (overloading is cut)

subtest('neg method - tensor negation', sub {
    my $t = Tensor->initialize([3], [1, -2, 3]);
    my $result = $t->neg;

    isa_ok( $result, 'Tensor', 'neg returns a Tensor' );
    is( $result->at(0), -1, 'element at 0 is -1' );
    is( $result->at(1), 2, 'element at 1 is 2' );
    is( $result->at(2), -3, 'element at 2 is -3' );
});

# left out: 'neg method - using overloaded - operator (unary)', of an overloaded operator (overloading is cut)

subtest('abs method - tensor absolute value', sub {
    my $t = Tensor->initialize([3], [-5, 0, 5]);
    my $result = $t->abs;

    isa_ok( $result, 'Tensor', 'abs returns a Tensor' );
    is( $result->at(0), 5, 'element at 0 is 5' );
    is( $result->at(1), 0, 'element at 1 is 0' );
    is( $result->at(2), 5, 'element at 2 is 5' );
});

# left out: 'math operations - 2D tensors', of an overloaded operator (overloading is cut)

# left out: 'math operations - 3D tensors', of an overloaded operator (overloading is cut)

# left out: 'math operations - with floating point numbers', of an overloaded operator (overloading is cut)

# left out: 'chained operations', of an overloaded operator (overloading is cut)
}

say "# 000-tensor/030-validation.t";
{
# Test Tensor data size validation
subtest('Tensor data size validation', sub {
    my $error;

    # Valid tensor should work
    my $t = Tensor->new(data => [1, 2, 3, 4], shape => [2, 2]);
    isa_ok($t, 'Tensor', 'Tensor with matching data size works');

    # Invalid data size should throw Error
    try {
        Tensor->new(data => [1, 2, 3], shape => [2, 2]);
    } catch ($e) {
        $error = $e;
    }

    like($error, 'throws error for mismatched size');
    like($error, 'error shows expected vs actual');
});

# Test Tensor index bounds validation
subtest('Tensor index bounds checking', sub {
    my $error;
    my $t = Tensor->new(data => [1, 2, 3, 4], shape => [2, 2]);

    # Valid index should work
    my $val = $t->index_data_array(0);
    is($val, 1, 'index 0 is valid');

    $val = $t->index_data_array(3);
    is($val, 4, 'index 3 is valid');

    # Out of bounds (negative)
    try {
        $t->index_data_array(-1);
    } catch ($e) {
        $error = $e;
    }

    like($error, 'throws error for negative index');
    like($error, 'error shows the invalid index');

    # Out of bounds (too large)
    try {
        $t->index_data_array(4);
    } catch ($e) {
        $error = $e;
    }

    like($error, 'throws error for index >= size');
    like($error, 'error shows valid range');
});

# Test Tensor slice bounds validation
subtest('Tensor slice bounds checking', sub {
    my $error;
    my $t = Tensor->new(data => [1, 2, 3, 4, 5], shape => [5]);

    # Valid slice should work
    my @vals = $t->slice_data_array(0, 2, 4);
    is_deeply(\@vals, [1, 3, 5], 'valid slice works');

    # Out of bounds in slice
    try {
        $t->slice_data_array(0, 2, 10);
    } catch ($e) {
        $error = $e;
    }

    like($error, 'throws error for out of bounds slice');
    like($error, 'error identifies the bad index');
});
}

say "# 000-tensor/040-comparisons.t";
{
subtest('eq method - tensor equality with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->eq(2);

    isa_ok( $result, 'Tensor', 'eq returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (1 == 2 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (2 == 2 is true)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 == 2 is false)' );
});

subtest('eq method - element-wise tensor equality', sub {
    my $t1 = Tensor->initialize([3], [1, 2, 3]);
    my $t2 = Tensor->initialize([3], [1, 5, 3]);
    my $result = $t1->eq($t2);

    isa_ok( $result, 'Tensor', 'eq returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (1 == 1 is true)' );
    is( $result->at(1), 0, 'element at 1 is 0 (2 == 5 is false)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 == 3 is true)' );
});

# left out: 'eq method - using overloaded == operator', of an overloaded operator (overloading is cut)

subtest('ne method - tensor inequality with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->ne(2);

    isa_ok( $result, 'Tensor', 'ne returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (1 != 2 is true)' );
    is( $result->at(1), 0, 'element at 1 is 0 (2 != 2 is false)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 != 2 is true)' );
});

subtest('ne method - element-wise tensor inequality', sub {
    my $t1 = Tensor->initialize([3], [1, 2, 3]);
    my $t2 = Tensor->initialize([3], [1, 5, 3]);
    my $result = $t1->ne($t2);

    isa_ok( $result, 'Tensor', 'ne returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (1 != 1 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (2 != 5 is true)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 != 3 is false)' );
});

# left out: 'ne method - using overloaded != operator', of an overloaded operator (overloading is cut)

subtest('lt method - tensor less than with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->lt(2);

    isa_ok( $result, 'Tensor', 'lt returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (1 < 2 is true)' );
    is( $result->at(1), 0, 'element at 1 is 0 (2 < 2 is false)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 < 2 is false)' );
});

subtest('lt method - element-wise tensor less than', sub {
    my $t1 = Tensor->initialize([3], [1, 5, 3]);
    my $t2 = Tensor->initialize([3], [2, 4, 3]);
    my $result = $t1->lt($t2);

    isa_ok( $result, 'Tensor', 'lt returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (1 < 2 is true)' );
    is( $result->at(1), 0, 'element at 1 is 0 (5 < 4 is false)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 < 3 is false)' );
});

# left out: 'lt method - using overloaded < operator', of an overloaded operator (overloading is cut)

subtest('le method - tensor less than or equal with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->le(2);

    isa_ok( $result, 'Tensor', 'le returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (1 <= 2 is true)' );
    is( $result->at(1), 1, 'element at 1 is 1 (2 <= 2 is true)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 <= 2 is false)' );
});

subtest('le method - element-wise tensor less than or equal', sub {
    my $t1 = Tensor->initialize([3], [1, 5, 3]);
    my $t2 = Tensor->initialize([3], [2, 4, 3]);
    my $result = $t1->le($t2);

    isa_ok( $result, 'Tensor', 'le returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (1 <= 2 is true)' );
    is( $result->at(1), 0, 'element at 1 is 0 (5 <= 4 is false)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 <= 3 is true)' );
});

# left out: 'le method - using overloaded <= operator', of an overloaded operator (overloading is cut)

subtest('gt method - tensor greater than with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->gt(2);

    isa_ok( $result, 'Tensor', 'gt returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (1 > 2 is false)' );
    is( $result->at(1), 0, 'element at 1 is 0 (2 > 2 is false)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 > 2 is true)' );
});

subtest('gt method - element-wise tensor greater than', sub {
    my $t1 = Tensor->initialize([3], [1, 5, 3]);
    my $t2 = Tensor->initialize([3], [2, 4, 3]);
    my $result = $t1->gt($t2);

    isa_ok( $result, 'Tensor', 'gt returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (1 > 2 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (5 > 4 is true)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 > 3 is false)' );
});

# left out: 'gt method - using overloaded > operator', of an overloaded operator (overloading is cut)

subtest('ge method - tensor greater than or equal with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->ge(2);

    isa_ok( $result, 'Tensor', 'ge returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (1 >= 2 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (2 >= 2 is true)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 >= 2 is true)' );
});

subtest('ge method - element-wise tensor greater than or equal', sub {
    my $t1 = Tensor->initialize([3], [1, 5, 3]);
    my $t2 = Tensor->initialize([3], [2, 4, 3]);
    my $result = $t1->ge($t2);

    isa_ok( $result, 'Tensor', 'ge returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (1 >= 2 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (5 >= 4 is true)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 >= 3 is true)' );
});

# left out: 'ge method - using overloaded >= operator', of an overloaded operator (overloading is cut)

subtest('cmp method - tensor three-way comparison with scalar', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->cmp(2);

    isa_ok( $result, 'Tensor', 'cmp returns a Tensor' );
    is( $result->at(0), -1, 'element at 0 is -1 (1 <=> 2)' );
    is( $result->at(1), 0, 'element at 1 is 0 (2 <=> 2)' );
    is( $result->at(2), 1, 'element at 2 is 1 (3 <=> 2)' );
});

subtest('cmp method - element-wise tensor three-way comparison', sub {
    my $t1 = Tensor->initialize([3], [1, 5, 3]);
    my $t2 = Tensor->initialize([3], [2, 4, 3]);
    my $result = $t1->cmp($t2);

    isa_ok( $result, 'Tensor', 'cmp returns a Tensor' );
    is( $result->at(0), -1, 'element at 0 is -1 (1 <=> 2)' );
    is( $result->at(1), 1, 'element at 1 is 1 (5 <=> 4)' );
    is( $result->at(2), 0, 'element at 2 is 0 (3 <=> 3)' );
});

# left out: 'cmp method - using overloaded <=> operator', of an overloaded operator (overloading is cut)

# left out: 'comparison operations - 2D tensors', of an overloaded operator (overloading is cut)

# left out: 'comparison operations - with floating point numbers', of an overloaded operator (overloading is cut)

# left out: 'comparison operations - with negative numbers', of an overloaded operator (overloading is cut)
}

say "# 000-tensor/050-logical-math.t";
{
subtest('not method - logical NOT on tensor', sub {
    my $t = Tensor->initialize([3], [0, 1, 2]);
    my $result = $t->not;

    isa_ok( $result, 'Tensor', 'not returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (!0 is true)' );
    is( $result->at(1), 0, 'element at 1 is 0 (!1 is false)' );
    is( $result->at(2), 0, 'element at 2 is 0 (!2 is false)' );
});

# left out: 'not method - using overloaded ! operator', of an overloaded operator (overloading is cut)

subtest('and method - logical AND with scalar', sub {
    my $t = Tensor->initialize([3], [0, 1, 2]);
    my $result = $t->and(1);

    isa_ok( $result, 'Tensor', 'and returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (0 && 1 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (1 && 1 is true)' );
    is( $result->at(2), 1, 'element at 2 is 1 (2 && 1 is true)' );
});

subtest('and method - logical AND with scalar zero', sub {
    my $t = Tensor->initialize([3], [0, 1, 2]);
    my $result = $t->and(0);

    isa_ok( $result, 'Tensor', 'and returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (0 && 0 is false)' );
    is( $result->at(1), 0, 'element at 1 is 0 (1 && 0 is false)' );
    is( $result->at(2), 0, 'element at 2 is 0 (2 && 0 is false)' );
});

subtest('and method - element-wise logical AND', sub {
    my $t1 = Tensor->initialize([4], [0, 0, 1, 2]);
    my $t2 = Tensor->initialize([4], [0, 1, 0, 3]);
    my $result = $t1->and($t2);

    isa_ok( $result, 'Tensor', 'and returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (0 && 0 is false)' );
    is( $result->at(1), 0, 'element at 1 is 0 (0 && 1 is false)' );
    is( $result->at(2), 0, 'element at 2 is 0 (1 && 0 is false)' );
    is( $result->at(3), 1, 'element at 3 is 1 (2 && 3 is true)' );
});

subtest('or method - logical OR with scalar', sub {
    my $t = Tensor->initialize([3], [0, 1, 2]);
    my $result = $t->or(0);

    isa_ok( $result, 'Tensor', 'or returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (0 || 0 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (1 || 0 is true)' );
    is( $result->at(2), 1, 'element at 2 is 1 (2 || 0 is true)' );
});

subtest('or method - logical OR with scalar non-zero', sub {
    my $t = Tensor->initialize([3], [0, 1, 2]);
    my $result = $t->or(1);

    isa_ok( $result, 'Tensor', 'or returns a Tensor' );
    is( $result->at(0), 1, 'element at 0 is 1 (0 || 1 is true)' );
    is( $result->at(1), 1, 'element at 1 is 1 (1 || 1 is true)' );
    is( $result->at(2), 1, 'element at 2 is 1 (2 || 1 is true)' );
});

subtest('or method - element-wise logical OR', sub {
    my $t1 = Tensor->initialize([4], [0, 0, 1, 2]);
    my $t2 = Tensor->initialize([4], [0, 1, 0, 3]);
    my $result = $t1->or($t2);

    isa_ok( $result, 'Tensor', 'or returns a Tensor' );
    is( $result->at(0), 0, 'element at 0 is 0 (0 || 0 is false)' );
    is( $result->at(1), 1, 'element at 1 is 1 (0 || 1 is true)' );
    is( $result->at(2), 1, 'element at 2 is 1 (1 || 0 is true)' );
    is( $result->at(3), 1, 'element at 3 is 1 (2 || 3 is true)' );
});

# left out: 'logical operations - 2D tensors', of an overloaded operator (overloading is cut)

# left out: 'logical operations - with negative numbers', of an overloaded operator (overloading is cut)

# left out: 'combining logical operations', of an overloaded operator (overloading is cut)

# left out: 'logical operations with comparison results', of an overloaded operator (overloading is cut)

subtest('logical operations - 3D tensors', sub {
    my $t1 = Tensor->initialize([2, 2, 2], [0, 1, 0, 1, 1, 0, 1, 0]);
    my $t2 = Tensor->initialize([2, 2, 2], [0, 0, 1, 1, 0, 1, 1, 1]);

    my $and_result = $t1->and($t2);
    is( $and_result->at(0, 0, 0), 0, 'AND at (0,0,0)' );
    is( $and_result->at(0, 0, 1), 0, 'AND at (0,0,1)' );
    is( $and_result->at(0, 1, 1), 1, 'AND at (0,1,1)' );

    my $or_result = $t1->or($t2);
    is( $or_result->at(0, 0, 0), 0, 'OR at (0,0,0)' );
    is( $or_result->at(0, 0, 1), 1, 'OR at (0,0,1)' );
    is( $or_result->at(0, 1, 0), 1, 'OR at (0,1,0)' );
});
}

say "# 000-tensor/060-numerical.t";
{
subtest('trunc method - truncate to integer part', sub {
    my $t = Tensor->initialize([5], [1.2, 1.7, -2.3, -2.9, 0.5]);
    my $result = $t->trunc;

    isa_ok( $result, 'Tensor', 'trunc returns a Tensor' );
    is( $result->at(0), 1, 'trunc(1.2) is 1' );
    is( $result->at(1), 1, 'trunc(1.7) is 1' );
    is( $result->at(2), -2, 'trunc(-2.3) is -2' );
    is( $result->at(3), -2, 'trunc(-2.9) is -2' );
    is( $result->at(4), 0, 'trunc(0.5) is 0' );
});

subtest('trunc method - with integer values', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->trunc;

    is( $result->at(0), 1, 'trunc(1) is 1' );
    is( $result->at(1), 2, 'trunc(2) is 2' );
    is( $result->at(2), 3, 'trunc(3) is 3' );
});

subtest('fract method - fractional part', sub {
    my $t = Tensor->initialize([5], [1.2, 1.7, -2.3, -2.9, 0.5]);
    my $result = $t->fract;

    isa_ok( $result, 'Tensor', 'fract returns a Tensor' );

    # Note: fract is defined as int($n) - $n, so results are negative for positive numbers
    # fract(1.2) = int(1.2) - 1.2 = 1 - 1.2 = -0.2
    ok( abs($result->at(0) - (-0.2)) < 0.0001, 'fract(1.2) is approximately -0.2' );
    ok( abs($result->at(1) - (-0.7)) < 0.0001, 'fract(1.7) is approximately -0.7' );
    ok( abs($result->at(2) - (0.3)) < 0.0001, 'fract(-2.3) is approximately 0.3' );
    ok( abs($result->at(3) - (0.9)) < 0.0001, 'fract(-2.9) is approximately 0.9' );
    ok( abs($result->at(4) - (-0.5)) < 0.0001, 'fract(0.5) is approximately -0.5' );
});

subtest('fract method - with integer values', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->fract;

    is( $result->at(0), 0, 'fract(1) is 0' );
    is( $result->at(1), 0, 'fract(2) is 0' );
    is( $result->at(2), 0, 'fract(3) is 0' );
});

subtest('round_down method - floor function', sub {
    my $t = Tensor->initialize([5], [1.2, 1.7, -2.3, -2.9, 0.5]);
    my $result = $t->round_down;

    isa_ok( $result, 'Tensor', 'round_down returns a Tensor' );
    is( $result->at(0), 1, 'round_down(1.2) is 1' );
    is( $result->at(1), 1, 'round_down(1.7) is 1' );
    is( $result->at(2), -3, 'round_down(-2.3) is -3' );
    is( $result->at(3), -3, 'round_down(-2.9) is -3' );
    is( $result->at(4), 0, 'round_down(0.5) is 0' );
});

subtest('round_down method - with integer values', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->round_down;

    is( $result->at(0), 1, 'round_down(1) is 1' );
    is( $result->at(1), 2, 'round_down(2) is 2' );
    is( $result->at(2), 3, 'round_down(3) is 3' );
});

subtest('round_up method - ceiling function', sub {
    my $t = Tensor->initialize([5], [1.2, 1.7, -2.3, -2.9, 0.5]);
    my $result = $t->round_up;

    isa_ok( $result, 'Tensor', 'round_up returns a Tensor' );
    is( $result->at(0), 2, 'round_up(1.2) is 2' );
    is( $result->at(1), 2, 'round_up(1.7) is 2' );
    is( $result->at(2), -2, 'round_up(-2.3) is -2' );
    is( $result->at(3), -2, 'round_up(-2.9) is -2' );
    is( $result->at(4), 1, 'round_up(0.5) is 1' );
});

subtest('round_up method - with integer values', sub {
    my $t = Tensor->initialize([3], [1, 2, 3]);
    my $result = $t->round_up;

    is( $result->at(0), 1, 'round_up(1) is 1' );
    is( $result->at(1), 2, 'round_up(2) is 2' );
    is( $result->at(2), 3, 'round_up(3) is 3' );
});

subtest('clamp method - restricting values to range', sub {
    my $t = Tensor->initialize([5], [-5, 0, 5, 10, 15]);
    my $result = $t->clamp(0, 10);

    isa_ok( $result, 'Tensor', 'clamp returns a Tensor' );
    is( $result->at(0), 0, 'clamp(-5, 0, 10) is 0' );
    is( $result->at(1), 0, 'clamp(0, 0, 10) is 0' );
    is( $result->at(2), 5, 'clamp(5, 0, 10) is 5' );
    is( $result->at(3), 10, 'clamp(10, 0, 10) is 10' );
    is( $result->at(4), 10, 'clamp(15, 0, 10) is 10' );
});

subtest('clamp method - with floating point bounds', sub {
    my $t = Tensor->initialize([5], [-1.5, 0.5, 2.5, 4.5, 6.5]);
    my $result = $t->clamp(1.0, 5.0);

    is( $result->at(0), 1.0, 'clamp(-1.5, 1.0, 5.0) is 1.0' );
    is( $result->at(1), 1.0, 'clamp(0.5, 1.0, 5.0) is 1.0' );
    is( $result->at(2), 2.5, 'clamp(2.5, 1.0, 5.0) is 2.5' );
    is( $result->at(3), 4.5, 'clamp(4.5, 1.0, 5.0) is 4.5' );
    is( $result->at(4), 5.0, 'clamp(6.5, 1.0, 5.0) is 5.0' );
});

subtest('clamp method - negative range', sub {
    my $t = Tensor->initialize([5], [-10, -5, 0, 5, 10]);
    my $result = $t->clamp(-5, 5);

    is( $result->at(0), -5, 'clamp(-10, -5, 5) is -5' );
    is( $result->at(1), -5, 'clamp(-5, -5, 5) is -5' );
    is( $result->at(2), 0, 'clamp(0, -5, 5) is 0' );
    is( $result->at(3), 5, 'clamp(5, -5, 5) is 5' );
    is( $result->at(4), 5, 'clamp(10, -5, 5) is 5' );
});

subtest('min method - element-wise minimum with scalar', sub {
    my $t = Tensor->initialize([5], [1, 2, 3, 4, 5]);
    my $result = $t->min(3);

    isa_ok( $result, 'Tensor', 'min returns a Tensor' );
    is( $result->at(0), 1, 'min(1, 3) is 1' );
    is( $result->at(1), 2, 'min(2, 3) is 2' );
    is( $result->at(2), 3, 'min(3, 3) is 3' );
    is( $result->at(3), 3, 'min(4, 3) is 3' );
    is( $result->at(4), 3, 'min(5, 3) is 3' );
});

subtest('min method - element-wise minimum with tensor', sub {
    my $t1 = Tensor->initialize([5], [1, 5, 3, 7, 2]);
    my $t2 = Tensor->initialize([5], [3, 2, 4, 6, 8]);
    my $result = $t1->min($t2);

    isa_ok( $result, 'Tensor', 'min returns a Tensor' );
    is( $result->at(0), 1, 'min(1, 3) is 1' );
    is( $result->at(1), 2, 'min(5, 2) is 2' );
    is( $result->at(2), 3, 'min(3, 4) is 3' );
    is( $result->at(3), 6, 'min(7, 6) is 6' );
    is( $result->at(4), 2, 'min(2, 8) is 2' );
});

subtest('min method - with negative numbers', sub {
    my $t1 = Tensor->initialize([5], [-5, -2, 0, 2, 5]);
    my $t2 = Tensor->initialize([5], [-3, -4, 1, 3, 4]);
    my $result = $t1->min($t2);

    is( $result->at(0), -5, 'min(-5, -3) is -5' );
    is( $result->at(1), -4, 'min(-2, -4) is -4' );
    is( $result->at(2), 0, 'min(0, 1) is 0' );
    is( $result->at(3), 2, 'min(2, 3) is 2' );
    is( $result->at(4), 4, 'min(5, 4) is 4' );
});

subtest('max method - element-wise maximum with scalar', sub {
    my $t = Tensor->initialize([5], [1, 2, 3, 4, 5]);
    my $result = $t->max(3);

    isa_ok( $result, 'Tensor', 'max returns a Tensor' );
    is( $result->at(0), 3, 'max(1, 3) is 3' );
    is( $result->at(1), 3, 'max(2, 3) is 3' );
    is( $result->at(2), 3, 'max(3, 3) is 3' );
    is( $result->at(3), 4, 'max(4, 3) is 4' );
    is( $result->at(4), 5, 'max(5, 3) is 5' );
});

subtest('max method - element-wise maximum with tensor', sub {
    my $t1 = Tensor->initialize([5], [1, 5, 3, 7, 2]);
    my $t2 = Tensor->initialize([5], [3, 2, 4, 6, 8]);
    my $result = $t1->max($t2);

    isa_ok( $result, 'Tensor', 'max returns a Tensor' );
    is( $result->at(0), 3, 'max(1, 3) is 3' );
    is( $result->at(1), 5, 'max(5, 2) is 5' );
    is( $result->at(2), 4, 'max(3, 4) is 4' );
    is( $result->at(3), 7, 'max(7, 6) is 7' );
    is( $result->at(4), 8, 'max(2, 8) is 8' );
});

subtest('max method - with negative numbers', sub {
    my $t1 = Tensor->initialize([5], [-5, -2, 0, 2, 5]);
    my $t2 = Tensor->initialize([5], [-3, -4, 1, 3, 4]);
    my $result = $t1->max($t2);

    is( $result->at(0), -3, 'max(-5, -3) is -3' );
    is( $result->at(1), -2, 'max(-2, -4) is -2' );
    is( $result->at(2), 1, 'max(0, 1) is 1' );
    is( $result->at(3), 3, 'max(2, 3) is 3' );
    is( $result->at(4), 5, 'max(5, 4) is 5' );
});

subtest('numerical operations - 2D tensors', sub {
    my $t = Tensor->initialize([2, 2], [1.7, -2.3, 3.9, -4.1]);

    my $trunc_result = $t->trunc;
    is( $trunc_result->at(0, 0), 1, 'trunc at (0,0)' );
    is( $trunc_result->at(0, 1), -2, 'trunc at (0,1)' );
    is( $trunc_result->at(1, 0), 3, 'trunc at (1,0)' );
    is( $trunc_result->at(1, 1), -4, 'trunc at (1,1)' );

    my $round_up_result = $t->round_up;
    is( $round_up_result->at(0, 0), 2, 'round_up at (0,0)' );
    is( $round_up_result->at(0, 1), -2, 'round_up at (0,1)' );
    is( $round_up_result->at(1, 0), 4, 'round_up at (1,0)' );
    is( $round_up_result->at(1, 1), -4, 'round_up at (1,1)' );

    my $clamp_result = $t->clamp(0, 3);
    is( $clamp_result->at(0, 0), 1.7, 'clamp at (0,0)' );
    is( $clamp_result->at(0, 1), 0, 'clamp at (0,1)' );
    is( $clamp_result->at(1, 0), 3, 'clamp at (1,0)' );
    is( $clamp_result->at(1, 1), 0, 'clamp at (1,1)' );
});

subtest('numerical operations - 3D tensors', sub {
    my $t = Tensor->initialize([2, 2, 2], [1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5]);

    my $trunc_result = $t->trunc;
    is( $trunc_result->at(0, 0, 0), 1, 'trunc at (0,0,0)' );
    is( $trunc_result->at(1, 1, 1), 8, 'trunc at (1,1,1)' );

    my $round_down_result = $t->round_down;
    is( $round_down_result->at(0, 0, 0), 1, 'round_down at (0,0,0)' );
    is( $round_down_result->at(1, 1, 1), 8, 'round_down at (1,1,1)' );

    my $clamp_result = $t->clamp(3, 7);
    is( $clamp_result->at(0, 0, 0), 3, 'clamp at (0,0,0)' );
    is( $clamp_result->at(0, 1, 1), 4.5, 'clamp at (0,1,1)' );
    is( $clamp_result->at(1, 1, 1), 7, 'clamp at (1,1,1)' );
});

subtest('combining min and max operations', sub {
    my $t = Tensor->initialize([5], [-10, -5, 0, 5, 10]);

    # Using max to set lower bound
    my $lower_bounded = $t->max(-3);
    is( $lower_bounded->at(0), -3, 'max(-10, -3) is -3' );
    is( $lower_bounded->at(1), -3, 'max(-5, -3) is -3' );
    is( $lower_bounded->at(2), 0, 'max(0, -3) is 0' );

    # Using min to set upper bound
    my $upper_bounded = $t->min(3);
    is( $upper_bounded->at(2), 0, 'min(0, 3) is 0' );
    is( $upper_bounded->at(3), 3, 'min(5, 3) is 3' );
    is( $upper_bounded->at(4), 3, 'min(10, 3) is 3' );

    # Combining both (like clamp)
    my $bounded = $t->max(-3)->min(3);
    is( $bounded->at(0), -3, 'bounded value at 0' );
    is( $bounded->at(2), 0, 'bounded value at 2' );
    is( $bounded->at(4), 3, 'bounded value at 4' );
});
}

say "# 000-tensor/070-reductions.t";
{
subtest('sum method - 1D tensor sum', sub {
    my $t = Tensor->initialize([5], [1, 2, 3, 4, 5]);
    my $sum = $t->sum;

    is( $sum, 15, 'sum of [1,2,3,4,5] is 15' );
});

subtest('sum method - 1D tensor with zeros', sub {
    my $t = Tensor->zeros([5]);
    my $sum = $t->sum;

    is( $sum, 0, 'sum of zeros is 0' );
});

subtest('sum method - 1D tensor with negative numbers', sub {
    my $t = Tensor->initialize([5], [-2, -1, 0, 1, 2]);
    my $sum = $t->sum;

    is( $sum, 0, 'sum of [-2,-1,0,1,2] is 0' );
});

subtest('sum method - 1D tensor with floating point numbers', sub {
    my $t = Tensor->initialize([4], [1.5, 2.5, 3.5, 4.5]);
    my $sum = $t->sum;

    is( $sum, 12.0, 'sum of [1.5,2.5,3.5,4.5] is 12.0' );
});

subtest('sum method - 2D tensor sum', sub {
    my $t = Tensor->initialize([2, 3], [1, 2, 3, 4, 5, 6]);
    my $sum = $t->sum;

    is( $sum, 21, 'sum of 2x3 tensor is 21' );
});

subtest('sum method - 2D tensor with negatives', sub {
    my $t = Tensor->initialize([2, 2], [1, -2, 3, -4]);
    my $sum = $t->sum;

    is( $sum, -2, 'sum of [1,-2,3,-4] is -2' );
});

subtest('sum method - 3D tensor sum', sub {
    my $t = Tensor->initialize([2, 2, 2], [1..8]);
    my $sum = $t->sum;

    is( $sum, 36, 'sum of 2x2x2 tensor [1..8] is 36' );
});

subtest('sum method - large tensor', sub {
    my $t = Tensor->ones([10, 10]);
    my $sum = $t->sum;

    is( $sum, 100, 'sum of 10x10 ones tensor is 100' );
});

subtest('min_value method - 1D tensor minimum', sub {
    my $t = Tensor->initialize([5], [5, 2, 8, 1, 6]);
    my $min = $t->min_value;

    is( $min, 1, 'minimum of [5,2,8,1,6] is 1' );
});

subtest('min_value method - 1D tensor with negative numbers', sub {
    my $t = Tensor->initialize([5], [5, -2, 8, -10, 6]);
    my $min = $t->min_value;

    is( $min, -10, 'minimum of [5,-2,8,-10,6] is -10' );
});

subtest('min_value method - 1D tensor with all same values', sub {
    my $t = Tensor->initialize([5], [7, 7, 7, 7, 7]);
    my $min = $t->min_value;

    is( $min, 7, 'minimum of all 7s is 7' );
});

subtest('min_value method - 1D tensor with floating point numbers', sub {
    my $t = Tensor->initialize([5], [1.5, 2.3, 0.9, 3.7, 2.1]);
    my $min = $t->min_value;

    is( $min, 0.9, 'minimum of floating point values is 0.9' );
});

subtest('min_value method - 2D tensor minimum', sub {
    my $t = Tensor->initialize([2, 3], [9, 2, 7, 4, 1, 8]);
    my $min = $t->min_value;

    is( $min, 1, 'minimum of 2x3 tensor is 1' );
});

subtest('min_value method - 2D tensor with negatives', sub {
    my $t = Tensor->initialize([2, 2], [5, -3, 2, -7]);
    my $min = $t->min_value;

    is( $min, -7, 'minimum of [5,-3,2,-7] is -7' );
});

subtest('min_value method - 3D tensor minimum', sub {
    my $t = Tensor->initialize([2, 2, 2], [8, 3, 6, 1, 9, 2, 7, 4]);
    my $min = $t->min_value;

    is( $min, 1, 'minimum of 3D tensor is 1' );
});

subtest('max_value method - 1D tensor maximum', sub {
    my $t = Tensor->initialize([5], [5, 2, 8, 1, 6]);
    my $max = $t->max_value;

    is( $max, 8, 'maximum of [5,2,8,1,6] is 8' );
});

subtest('max_value method - 1D tensor with negative numbers', sub {
    my $t = Tensor->initialize([5], [-5, -2, -8, -1, -6]);
    my $max = $t->max_value;

    is( $max, -1, 'maximum of all negatives is -1' );
});

subtest('max_value method - 1D tensor with all same values', sub {
    my $t = Tensor->initialize([5], [7, 7, 7, 7, 7]);
    my $max = $t->max_value;

    is( $max, 7, 'maximum of all 7s is 7' );
});

subtest('max_value method - 1D tensor with floating point numbers', sub {
    my $t = Tensor->initialize([5], [1.5, 2.3, 0.9, 3.7, 2.1]);
    my $max = $t->max_value;

    is( $max, 3.7, 'maximum of floating point values is 3.7' );
});

subtest('max_value method - 2D tensor maximum', sub {
    my $t = Tensor->initialize([2, 3], [9, 2, 7, 4, 1, 8]);
    my $max = $t->max_value;

    is( $max, 9, 'maximum of 2x3 tensor is 9' );
});

subtest('max_value method - 2D tensor with negatives and positives', sub {
    my $t = Tensor->initialize([2, 2], [5, -3, 2, -7]);
    my $max = $t->max_value;

    is( $max, 5, 'maximum of [5,-3,2,-7] is 5' );
});

subtest('max_value method - 3D tensor maximum', sub {
    my $t = Tensor->initialize([2, 2, 2], [8, 3, 6, 1, 9, 2, 7, 4]);
    my $max = $t->max_value;

    is( $max, 9, 'maximum of 3D tensor is 9' );
});

# left out: 'reductions after operations', of an overloaded operator (overloading is cut)

subtest('reductions on constructed tensors', sub {
    my $t = Tensor->construct([5], sub (@arg) { $arg[0] * $arg[0] });

    is( $t->sum, 30, 'sum of [0,1,4,9,16] is 30' );
    is( $t->min_value, 0, 'min of squares is 0' );
    is( $t->max_value, 16, 'max of squares is 16' );
});

subtest('reductions on sequence tensors', sub {
    my $t = Tensor->sequence([10], 1);

    is( $t->sum, 55, 'sum of sequence [1..10] is 55' );
    is( $t->min_value, 1, 'min of sequence is 1' );
    is( $t->max_value, 10, 'max of sequence is 10' );
});

# left out: 'combined reductions and operations', of an overloaded operator (overloading is cut)

subtest('reductions on single element tensor', sub {
    my $t = Tensor->initialize([1], [42]);

    is( $t->sum, 42, 'sum of single element is 42' );
    is( $t->min_value, 42, 'min of single element is 42' );
    is( $t->max_value, 42, 'max of single element is 42' );
});

subtest('reductions on large tensors', sub {
    my $large = Tensor->sequence([100], 1);

    is( $large->sum, 5050, 'sum of [1..100] is 5050' );
    is( $large->min_value, 1, 'min of [1..100] is 1' );
    is( $large->max_value, 100, 'max of [1..100] is 100' );
});

# left out: 'reductions with mixed operations', of an overloaded operator (overloading is cut)
}

say "# 010-core/010-reduce_data_array.t";
{
## Vector

subtest('reduce_data_array method - basic reduction operations', sub {
    my $v = Vector->initialize(4, [ 1, 2, 3, 4 ] );

    # Test sum reduction
    my $sum = $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum, 10, 'reduce_data_array with addition gives sum (10)' );

    # Test product reduction
    my $product = $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1);
    is( $product, 24, 'reduce_data_array with multiplication gives product (24)' );

    # Test max reduction
    my $max = $v->reduce_data_array(sub (@arg) { $arg[0] > $arg[1] ? $arg[0] : $arg[1] }, 0);
    is( $max, 4, 'reduce_data_array with max gives maximum (4)' );

    # Test min reduction
    my $min = $v->reduce_data_array(sub (@arg) { $arg[0] < $arg[1] ? $arg[0] : $arg[1] }, 999);
    is( $min, 1, 'reduce_data_array with min gives minimum (1)' );
});

subtest('reduce_data_array method - with different initial values', sub {
    my $v = Vector->initialize(3, [ 2, 3, 4 ] );

    # Test with different initial values for sum
    is( $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0), 9, 'reduce_data_array with initial 0' );
    is( $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 10), 19, 'reduce_data_array with initial 10' );
    is( $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, -5), 4, 'reduce_data_array with initial -5' );

    # Test with different initial values for product
    is( $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1), 24, 'reduce_data_array product with initial 1' );
    is( $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 2), 48, 'reduce_data_array product with initial 2' );
});

subtest('reduce_data_array method - with floating point numbers', sub {
    my $v = Vector->initialize(3, [ 1.5, 2.5, 3.5 ] );

    my $sum = $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0.0);
    is( $sum, 7.5, 'reduce_data_array with floating point numbers' );

    my $product = $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1.0);
    is( $product, 13.125, 'reduce_data_array product with floating point numbers' );
});

subtest('reduce_data_array method - edge cases', sub {
    # Test with single element
    my $single = Vector->initialize(1, [ 42 ] );
    is( $single->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0), 42, 'reduce_data_array single element' );

    # Test with empty vector
    my $empty = Vector->initialize(0, [] );
    is( $empty->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 100), 100, 'reduce_data_array empty vector returns initial' );

    # Test with zeros
    my $zeros = Vector->initialize(3, [ 0, 0, 0 ] );
    is( $zeros->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0), 0, 'reduce_data_array zeros gives 0' );
});

subtest('reduce_data_array method - custom reduction operations', sub {
    my $v = Vector->initialize(4, [1, 2, 3, 4] );

    # Test multiplication reduction
    my $product = $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1);
    is( $product, 24, 'reduce_data_array with multiplication gives 1*2*3*4 = 24' );

    # Test string concatenation
    my $concat = $v->reduce_data_array(sub (@arg) { $arg[0] . $arg[1] }, '');
    is( $concat, '1234', 'reduce_data_array with concatenation gives "1234"' );

    # Test finding maximum with reduce_data_array
    my $max_reduce_data_array = $v->reduce_data_array(sub (@arg) { $arg[0] > $arg[1] ? $arg[0] : $arg[1] }, 0);
    is( $max_reduce_data_array, 4, 'reduce_data_array to find maximum gives 4' );

    # Test finding minimum with reduce_data_array
    my $min_reduce_data_array = $v->reduce_data_array(sub (@arg) { $arg[0] < $arg[1] ? $arg[0] : $arg[1] }, 999);
    is( $min_reduce_data_array, 1, 'reduce_data_array to find minimum gives 1' );
});

subtest('reduce_data_array method - with different initial values', sub {
    my $v = Vector->initialize(4, [2, 3, 4, 5] );

    # Test addition with different initial values
    my $sum_0 = $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum_0, 14, 'reduce_data_array with initial 0 gives sum 14' );

    my $sum_10 = $v->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 10);
    is( $sum_10, 24, 'reduce_data_array with initial 10 gives sum 24' );

    # Test multiplication with different initial values
    my $prod_1 = $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1);
    is( $prod_1, 120, 'reduce_data_array with initial 1 gives product 120' );

    my $prod_2 = $v->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 2);
    is( $prod_2, 240, 'reduce_data_array with initial 2 gives product 240' );
});

subtest('reduce_data_array method - edge cases', sub {
    # Test with single element
    my $single = Vector->initialize(1, [42] );
    my $result = $single->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $result, 42, 'reduce_data_array on single element works correctly' );

    # Test with zero vector
    my $zeros = Vector->initialize(4, [0, 0, 0, 0] );
    my $sum_zeros = $zeros->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum_zeros, 0, 'reduce_data_array on zero vector works correctly' );

    # Test with floating point
    my $float = Vector->initialize(4, [1.5, 2.5, 3.5, 4.5] );
    my $sum_float = $float->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum_float, 12.0, 'reduce_data_array with floating point works correctly' );
});

## Matrix

subtest('reduce method - custom reduction operations', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test multiplication reduction
    my $product = $m->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1);
    is( $product, 24, 'reduce with multiplication gives 1*2*3*4 = 24' );

    # Test string concatenation
    my $concat = $m->reduce_data_array(sub (@arg) { $arg[0] . $arg[1] }, '');
    is( $concat, '1234', 'reduce with concatenation gives "1234"' );

    # Test finding maximum with reduce
    my $max_reduce = $m->reduce_data_array(sub (@arg) { $arg[0] > $arg[1] ? $arg[0] : $arg[1] }, 0);
    is( $max_reduce, 4, 'reduce to find maximum gives 4' );

    # Test finding minimum with reduce
    my $min_reduce = $m->reduce_data_array(sub (@arg) { $arg[0] < $arg[1] ? $arg[0] : $arg[1] }, 999);
    is( $min_reduce, 1, 'reduce to find minimum gives 1' );
});

subtest('reduce method - with different initial values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [2, 3, 4, 5] );

    # Test addition with different initial values
    my $sum_0 = $m->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum_0, 14, 'reduce with initial 0 gives sum 14' );

    my $sum_10 = $m->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 10);
    is( $sum_10, 24, 'reduce with initial 10 gives sum 24' );

    # Test multiplication with different initial values
    my $prod_1 = $m->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 1);
    is( $prod_1, 120, 'reduce with initial 1 gives product 120' );

    my $prod_2 = $m->reduce_data_array(sub (@arg) { $arg[0] * $arg[1] }, 2);
    is( $prod_2, 240, 'reduce with initial 2 gives product 240' );
});

subtest('reduce method - edge cases', sub {
    # Test with single element
    my $single = Matrix->new( shape => [1, 1], data => [42] );
    my $result = $single->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $result, 42, 'reduce on single element works correctly' );

    # Test with zero matrix
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );
    my $sum_zeros = $zeros->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum_zeros, 0, 'reduce on zero matrix works correctly' );

    # Test with floating point
    my $float = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );
    my $sum_float = $float->reduce_data_array(sub (@arg) { $arg[0] + $arg[1] }, 0);
    is( $sum_float, 12.0, 'reduce with floating point works correctly' );
});
}

say "# 010-core/020-ops.t";
{
subtest('unary_op method - basic unary operations', sub {
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );

    # Test negation
    my $negated = $v->unary_op(sub (@arg) { -$arg[0] });
    isa_ok( $negated, 'Vector', 'unary_op returns a Vector' );
    is( $negated->size, 3, 'result has correct size' );
    is( $negated->at(0), -1, 'first element negated' );
    is( $negated->at(1), -2, 'second element negated' );
    is( $negated->at(2), -3, 'third element negated' );

    # Test squaring
    my $squared = $v->unary_op(sub (@arg) { $arg[0] * $arg[0] });
    isa_ok( $squared, 'Vector', 'unary_op returns a Vector' );
    is( $squared->at(0), 1, 'first element squared (1)' );
    is( $squared->at(1), 4, 'second element squared (4)' );
    is( $squared->at(2), 9, 'third element squared (9)' );

    # Test absolute value
    my $v2 = Vector->initialize(3, [ -1, 2, -3 ] );
    my $abs = $v2->unary_op(sub (@arg) { abs($arg[0]) });
    is( $abs->at(0), 1, 'absolute value of -1 is 1' );
    is( $abs->at(1), 2, 'absolute value of 2 is 2' );
    is( $abs->at(2), 3, 'absolute value of -3 is 3' );
});

subtest('unary_op method - with floating point operations', sub {
    my $v = Vector->initialize(3, [ 1.5, 2.5, 3.5 ] );

    # Test doubling
    my $doubled = $v->unary_op(sub (@arg) { $arg[0] * 2 });
    is( $doubled->at(0), 3.0, 'doubled first element' );
    is( $doubled->at(1), 5.0, 'doubled second element' );
    is( $doubled->at(2), 7.0, 'doubled third element' );

    # Test square root (approximate)
    my $v2 = Vector->initialize(3, [ 4, 9, 16 ] );
    my $sqrt = $v2->unary_op(sub (@arg) { sqrt($arg[0]) });
    is( $sqrt->at(0), 2, 'square root of 4 is 2' );
    is( $sqrt->at(1), 3, 'square root of 9 is 3' );
    is( $sqrt->at(2), 4, 'square root of 16 is 4' );
});

subtest('binary_op method - with scalar values', sub {
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );

    # Test addition with scalar
    my $added = $v->binary_op(sub (@arg) { $arg[0] + $arg[1] }, 5);
    isa_ok( $added, 'Vector', 'binary_op returns a Vector' );
    is( $added->size, 3, 'result has correct size' );
    is( $added->at(0), 6, 'first element + 5 = 6' );
    is( $added->at(1), 7, 'second element + 5 = 7' );
    is( $added->at(2), 8, 'third element + 5 = 8' );

    # Test multiplication with scalar
    my $multiplied = $v->binary_op(sub (@arg) { $arg[0] * $arg[1] }, 2);
    is( $multiplied->at(0), 2, 'first element * 2 = 2' );
    is( $multiplied->at(1), 4, 'second element * 2 = 4' );
    is( $multiplied->at(2), 6, 'third element * 2 = 6' );

    # Test division with scalar
    my $divided = $v->binary_op(sub (@arg) { $arg[0] / $arg[1] }, 2);
    is( $divided->at(0), 0.5, 'first element / 2 = 0.5' );
    is( $divided->at(1), 1, 'second element / 2 = 1' );
    is( $divided->at(2), 1.5, 'third element / 2 = 1.5' );
});

subtest('binary_op method - with another vector', sub {
    my $v1 = Vector->initialize(3, [ 1, 2, 3 ] );
    my $v2 = Vector->initialize(3, [ 4, 5, 6 ] );

    # Test addition with vector
    my $added = $v1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $v2);
    isa_ok( $added, 'Vector', 'binary_op returns a Vector' );
    is( $added->size, 3, 'result has correct size' );
    is( $added->at(0), 5, 'first elements: 1 + 4 = 5' );
    is( $added->at(1), 7, 'second elements: 2 + 5 = 7' );
    is( $added->at(2), 9, 'third elements: 3 + 6 = 9' );

    # Test multiplication with vector
    my $multiplied = $v1->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $v2);
    is( $multiplied->at(0), 4, 'first elements: 1 * 4 = 4' );
    is( $multiplied->at(1), 10, 'second elements: 2 * 5 = 10' );
    is( $multiplied->at(2), 18, 'third elements: 3 * 6 = 18' );

    # Test subtraction with vector
    my $subtracted = $v2->binary_op(sub (@arg) { $arg[0] - $arg[1] }, $v1);
    is( $subtracted->at(0), 3, 'first elements: 4 - 1 = 3' );
    is( $subtracted->at(1), 3, 'second elements: 5 - 2 = 3' );
    is( $subtracted->at(2), 3, 'third elements: 6 - 3 = 3' );
});

subtest('binary_op method - with negative numbers', sub {
    my $v1 = Vector->initialize(3, [ -1, 2, -3 ] );
    my $v2 = Vector->initialize(3, [ 4, -5, 6 ] );

    # Test addition with negative numbers
    my $added = $v1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $v2);
    is( $added->at(0), 3, 'first elements: -1 + 4 = 3' );
    is( $added->at(1), -3, 'second elements: 2 + (-5) = -3' );
    is( $added->at(2), 3, 'third elements: -3 + 6 = 3' );

    # Test multiplication with negative numbers
    my $multiplied = $v1->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $v2);
    is( $multiplied->at(0), -4, 'first elements: -1 * 4 = -4' );
    is( $multiplied->at(1), -10, 'second elements: 2 * (-5) = -10' );
    is( $multiplied->at(2), -18, 'third elements: -3 * 6 = -18' );
});

subtest('binary_op method - with floating point numbers', sub {
    my $v1 = Vector->initialize(2, [ 1.5, 2.5 ] );
    my $v2 = Vector->initialize(2, [ 2.0, 3.0 ] );

    # Test addition with floating point
    my $added = $v1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $v2);
    is( $added->at(0), 3.5, 'first elements: 1.5 + 2.0 = 3.5' );
    is( $added->at(1), 5.5, 'second elements: 2.5 + 3.0 = 5.5' );

    # Test division with floating point
    my $divided = $v1->binary_op(sub (@arg) { $arg[0] / $arg[1] }, $v2);
    is( $divided->at(0), 0.75, 'first elements: 1.5 / 2.0 = 0.75' );
    is( $divided->at(1), 0.833333333333333, 'second elements: 2.5 / 3.0 ~~ 0.833' );
});

subtest('binary_op method - edge cases', sub {
    # Test with zero vector
    my $v = Vector->initialize(3, [ 1, 2, 3 ] );
    my $zeros = Vector->initialize(3, [ 0, 0, 0 ] );

    my $added = $v->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $zeros);
    is( $added->at(0), 1, 'adding zero vector preserves original' );
    is( $added->at(1), 2, 'adding zero vector preserves original' );
    is( $added->at(2), 3, 'adding zero vector preserves original' );

    # Test with scalar 0
    my $multiplied = $v->binary_op(sub (@arg) { $arg[0] * $arg[1] }, 0);
    is( $multiplied->at(0), 0, 'multiplying by 0 gives 0' );
    is( $multiplied->at(1), 0, 'multiplying by 0 gives 0' );
    is( $multiplied->at(2), 0, 'multiplying by 0 gives 0' );
});
}

say "# 010-core/120-ops.t";
{
my $matrix = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

subtest('unary_op method - basic unary operations', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test negation
    my $negated = $m->unary_op(sub (@arg) { -$arg[0] });
    isa_ok( $negated, 'Matrix', 'unary_op returns a Matrix' );
    is( $negated->rows, 2, 'result has correct number of rows' );
    is( $negated->cols, 2, 'result has correct number of columns' );
    is( $negated->at(0, 0), -1, 'element at (0,0) negated' );
    is( $negated->at(0, 1), -2, 'element at (0,1) negated' );
    is( $negated->at(1, 0), -3, 'element at (1,0) negated' );
    is( $negated->at(1, 1), -4, 'element at (1,1) negated' );

    # Test squaring
    my $squared = $m->unary_op(sub (@arg) { $arg[0] * $arg[0] });
    isa_ok( $squared, 'Matrix', 'unary_op returns a Matrix' );
    is( $squared->at(0, 0), 1, 'element at (0,0) squared (1)' );
    is( $squared->at(0, 1), 4, 'element at (0,1) squared (4)' );
    is( $squared->at(1, 0), 9, 'element at (1,0) squared (9)' );
    is( $squared->at(1, 1), 16, 'element at (1,1) squared (16)' );

    # Test absolute value
    my $m2 = Matrix->new( shape => [2, 2], data => [-1, 2, -3, 4] );
    my $abs = $m2->unary_op(sub (@arg) { abs($arg[0]) });
    is( $abs->at(0, 0), 1, 'absolute value of -1 is 1' );
    is( $abs->at(0, 1), 2, 'absolute value of 2 is 2' );
    is( $abs->at(1, 0), 3, 'absolute value of -3 is 3' );
    is( $abs->at(1, 1), 4, 'absolute value of 4 is 4' );
});

subtest('unary_op method - with floating point operations', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );

    # Test doubling
    my $doubled = $m->unary_op(sub (@arg) { $arg[0] * 2 });
    is( $doubled->at(0, 0), 3.0, 'doubled element at (0,0)' );
    is( $doubled->at(0, 1), 5.0, 'doubled element at (0,1)' );
    is( $doubled->at(1, 0), 7.0, 'doubled element at (1,0)' );
    is( $doubled->at(1, 1), 9.0, 'doubled element at (1,1)' );

    # Test square root (approximate)
    my $m2 = Matrix->new( shape => [2, 2], data => [4, 9, 16, 25] );
    my $sqrt = $m2->unary_op(sub (@arg) { sqrt($arg[0]) });
    is( $sqrt->at(0, 0), 2, 'square root of 4 is 2' );
    is( $sqrt->at(0, 1), 3, 'square root of 9 is 3' );
    is( $sqrt->at(1, 0), 4, 'square root of 16 is 4' );
    is( $sqrt->at(1, 1), 5, 'square root of 25 is 5' );
});

subtest('unary_op method - with larger matrices', sub {
    my $m = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );

    # Test negation
    my $negated = $m->unary_op(sub (@arg) { -$arg[0] });
    isa_ok( $negated, 'Matrix', 'unary_op returns a Matrix' );
    is( $negated->rows, 3, 'result has correct number of rows' );
    is( $negated->cols, 3, 'result has correct number of columns' );

    for my $i (0..2) {
        for my $j (0..2) {
            is( $negated->at($i, $j), -$m->at($i, $j), "element at ($i,$j) negated" );
        }
    }

    # Test squaring
    my $squared = $m->unary_op(sub (@arg) { $arg[0] * $arg[0] });

    for my $i (0..2) {
        for my $j (0..2) {
            my $expected = $m->at($i, $j) * $m->at($i, $j);
            is( $squared->at($i, $j), $expected, "element at ($i,$j) squared" );
        }
    }
});

subtest('binary_op method - with scalar values', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test addition with scalar
    my $added = $m->binary_op(sub (@arg) { $arg[0] + $arg[1] }, 5);
    isa_ok( $added, 'Matrix', 'binary_op returns a Matrix' );
    is( $added->rows, 2, 'result has correct number of rows' );
    is( $added->cols, 2, 'result has correct number of columns' );
    is( $added->at(0, 0), 6, 'element at (0,0) + 5 = 6' );
    is( $added->at(0, 1), 7, 'element at (0,1) + 5 = 7' );
    is( $added->at(1, 0), 8, 'element at (1,0) + 5 = 8' );
    is( $added->at(1, 1), 9, 'element at (1,1) + 5 = 9' );

    # Test multiplication with scalar
    my $multiplied = $m->binary_op(sub (@arg) { $arg[0] * $arg[1] }, 2);
    is( $multiplied->at(0, 0), 2, 'element at (0,0) * 2 = 2' );
    is( $multiplied->at(0, 1), 4, 'element at (0,1) * 2 = 4' );
    is( $multiplied->at(1, 0), 6, 'element at (1,0) * 2 = 6' );
    is( $multiplied->at(1, 1), 8, 'element at (1,1) * 2 = 8' );

    # Test division with scalar
    my $divided = $m->binary_op(sub (@arg) { $arg[0] / $arg[1] }, 2);
    is( $divided->at(0, 0), 0.5, 'element at (0,0) / 2 = 0.5' );
    is( $divided->at(0, 1), 1, 'element at (0,1) / 2 = 1' );
    is( $divided->at(1, 0), 1.5, 'element at (1,0) / 2 = 1.5' );
    is( $divided->at(1, 1), 2, 'element at (1,1) / 2 = 2' );
});

subtest('binary_op method - with vector', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $v = Vector->initialize(2, [5, 6] );

    # Test addition with vector (applies to each row)
    my $added = $m->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $v);
    isa_ok( $added, 'Matrix', 'binary_op returns a Matrix' );
    is( $added->rows, 2, 'result has correct number of rows' );
    is( $added->cols, 2, 'result has correct number of columns' );
    is( $added->at(0, 0), 6, 'element at (0,0) + vector[0] = 6' );
    is( $added->at(0, 1), 8, 'element at (0,1) + vector[1] = 8' );
    is( $added->at(1, 0), 8, 'element at (1,0) + vector[0] = 8' );
    is( $added->at(1, 1), 10, 'element at (1,1) + vector[1] = 10' );

    # Test multiplication with vector
    my $multiplied = $m->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $v);
    is( $multiplied->at(0, 0), 5, 'element at (0,0) * vector[0] = 5' );
    is( $multiplied->at(0, 1), 12, 'element at (0,1) * vector[1] = 12' );
    is( $multiplied->at(1, 0), 15, 'element at (1,0) * vector[0] = 15' );
    is( $multiplied->at(1, 1), 24, 'element at (1,1) * vector[1] = 24' );

    # Test subtraction with vector
    my $subtracted = $m->binary_op(sub (@arg) { $arg[0] - $arg[1] }, $v);
    is( $subtracted->at(0, 0), -4, 'element at (0,0) - vector[0] = -4' );
    is( $subtracted->at(0, 1), -4, 'element at (0,1) - vector[1] = -4' );
    is( $subtracted->at(1, 0), -2, 'element at (1,0) - vector[0] = -2' );
    is( $subtracted->at(1, 1), -2, 'element at (1,1) - vector[1] = -2' );
});

subtest('binary_op method - with another matrix', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [5, 6, 7, 8] );

    # Test addition with matrix
    my $added = $m1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $m2);
    isa_ok( $added, 'Matrix', 'binary_op returns a Matrix' );
    is( $added->rows, 2, 'result has correct number of rows' );
    is( $added->cols, 2, 'result has correct number of columns' );
    is( $added->at(0, 0), 6, 'element at (0,0): 1 + 5 = 6' );
    is( $added->at(0, 1), 8, 'element at (0,1): 2 + 6 = 8' );
    is( $added->at(1, 0), 10, 'element at (1,0): 3 + 7 = 10' );
    is( $added->at(1, 1), 12, 'element at (1,1): 4 + 8 = 12' );

    # Test multiplication with matrix
    my $multiplied = $m1->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $m2);
    is( $multiplied->at(0, 0), 5, 'element at (0,0): 1 * 5 = 5' );
    is( $multiplied->at(0, 1), 12, 'element at (0,1): 2 * 6 = 12' );
    is( $multiplied->at(1, 0), 21, 'element at (1,0): 3 * 7 = 21' );
    is( $multiplied->at(1, 1), 32, 'element at (1,1): 4 * 8 = 32' );

    # Test subtraction with matrix
    my $subtracted = $m1->binary_op(sub (@arg) { $arg[0] - $arg[1] }, $m2);
    is( $subtracted->at(0, 0), -4, 'element at (0,0): 1 - 5 = -4' );
    is( $subtracted->at(0, 1), -4, 'element at (0,1): 2 - 6 = -4' );
    is( $subtracted->at(1, 0), -4, 'element at (1,0): 3 - 7 = -4' );
    is( $subtracted->at(1, 1), -4, 'element at (1,1): 4 - 8 = -4' );
});

subtest('binary_op method - with negative numbers', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [-1, 2, -3, 4] );
    my $m2 = Matrix->new( shape => [2, 2], data => [3, -4, 5, -6] );

    # Test addition with negative numbers
    my $added = $m1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $m2);
    is( $added->at(0, 0), 2, 'element at (0,0): -1 + 3 = 2' );
    is( $added->at(0, 1), -2, 'element at (0,1): 2 + (-4) = -2' );
    is( $added->at(1, 0), 2, 'element at (1,0): -3 + 5 = 2' );
    is( $added->at(1, 1), -2, 'element at (1,1): 4 + (-6) = -2' );

    # Test multiplication with negative numbers
    my $multiplied = $m1->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $m2);
    is( $multiplied->at(0, 0), -3, 'element at (0,0): -1 * 3 = -3' );
    is( $multiplied->at(0, 1), -8, 'element at (0,1): 2 * (-4) = -8' );
    is( $multiplied->at(1, 0), -15, 'element at (1,0): -3 * 5 = -15' );
    is( $multiplied->at(1, 1), -24, 'element at (1,1): 4 * (-6) = -24' );
});

subtest('binary_op method - with floating point numbers', sub {
    my $m1 = Matrix->new( shape => [2, 2], data => [1.5, 2.5, 3.5, 4.5] );
    my $m2 = Matrix->new( shape => [2, 2], data => [2.0, 3.0, 4.0, 5.0] );

    # Test addition with floating point
    my $added = $m1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $m2);
    is( $added->at(0, 0), 3.5, 'element at (0,0): 1.5 + 2.0 = 3.5' );
    is( $added->at(0, 1), 5.5, 'element at (0,1): 2.5 + 3.0 = 5.5' );
    is( $added->at(1, 0), 7.5, 'element at (1,0): 3.5 + 4.0 = 7.5' );
    is( $added->at(1, 1), 9.5, 'element at (1,1): 4.5 + 5.0 = 9.5' );

    # Test division with floating point
    my $divided = $m1->binary_op(sub (@arg) { $arg[0] / $arg[1] }, $m2);
    is( $divided->at(0, 0), 0.75, 'element at (0,0): 1.5 / 2.0 = 0.75' );
    is( $divided->at(0, 1), 0.833333333333333, 'element at (0,1): 2.5 / 3.0 ~~ 0.833' );
    is( $divided->at(1, 0), 0.875, 'element at (1,0): 3.5 / 4.0 = 0.875' );
    is( $divided->at(1, 1), 0.9, 'element at (1,1): 4.5 / 5.0 = 0.9' );
});

subtest('binary_op method - with scalar zero', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );

    # Test addition with zero
    my $added = $m->binary_op(sub (@arg) { $arg[0] + $arg[1] }, 0);
    for my $i (0..1) {
        for my $j (0..1) {
            is( $added->at($i, $j), $m->at($i, $j), "adding zero preserves original at ($i,$j)" );
        }
    }

    # Test multiplication with zero
    my $multiplied = $m->binary_op(sub (@arg) { $arg[0] * $arg[1] }, 0);
    for my $i (0..1) {
        for my $j (0..1) {
            is( $multiplied->at($i, $j), 0, "multiplying by zero gives 0 at ($i,$j)" );
        }
    }
});

subtest('binary_op method - with zero matrix', sub {
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $zeros = Matrix->new( shape => [2, 2], data => [0, 0, 0, 0] );

    # Test addition with zero matrix
    my $added = $m->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $zeros);
    for my $i (0..1) {
        for my $j (0..1) {
            is( $added->at($i, $j), $m->at($i, $j), "adding zero matrix preserves original at ($i,$j)" );
        }
    }

    # Test multiplication with zero matrix
    my $multiplied = $m->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $zeros);
    for my $i (0..1) {
        for my $j (0..1) {
            is( $multiplied->at($i, $j), 0, "multiplying by zero matrix gives 0 at ($i,$j)" );
        }
    }
});

subtest('binary_op method - with larger matrices', sub {
    my $m1 = Matrix->new( shape => [3, 3], data => [1, 2, 3, 4, 5, 6, 7, 8, 9] );
    my $m2 = Matrix->new( shape => [3, 3], data => [2, 3, 4, 5, 6, 7, 8, 9, 10] );

    # Test addition with larger matrices
    my $added = $m1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $m2);
    isa_ok( $added, 'Matrix', 'binary_op returns a Matrix' );
    is( $added->rows, 3, 'result has correct number of rows' );
    is( $added->cols, 3, 'result has correct number of columns' );

    for my $i (0..2) {
        for my $j (0..2) {
            my $expected = $m1->at($i, $j) + $m2->at($i, $j);
            is( $added->at($i, $j), $expected, "element at ($i,$j) added correctly" );
        }
    }

    # Test multiplication with larger matrices
    my $multiplied = $m1->binary_op(sub (@arg) { $arg[0] * $arg[1] }, $m2);

    for my $i (0..2) {
        for my $j (0..2) {
            my $expected = $m1->at($i, $j) * $m2->at($i, $j);
            is( $multiplied->at($i, $j), $expected, "element at ($i,$j) multiplied correctly" );
        }
    }
});

subtest('binary_op method - edge cases', sub {
    # Test with single element matrix
    my $single1 = Matrix->new( shape => [1, 1], data => [42] );
    my $single2 = Matrix->new( shape => [1, 1], data => [2] );

    my $added = $single1->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $single2);
    is( $added->at(0, 0), 44, 'single element matrix addition works' );

    my $multiplied = $single1->binary_op(sub (@arg) { $arg[0] * $arg[1] }, 3);
    is( $multiplied->at(0, 0), 126, 'single element matrix scalar multiplication works' );

    # Test with vector of different size (should this work?)
    my $m = Matrix->new( shape => [2, 2], data => [1, 2, 3, 4] );
    my $v = Vector->initialize(3, [1, 2, 3] );

    # This might cause issues, but let's test the behavior
    # The behavior depends on implementation - might work or might error
    # Using lives_ok to test that it doesn't die (if it should work)
    # or dies_ok to test that it does die (if it should error)
    lives_ok(sub { $m->binary_op(sub (@arg) { $arg[0] + $arg[1] }, $v) }, 'binary_op with mismatched vector size should not die');
});
}
say "1..$tests";
