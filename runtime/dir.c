// File tests, `unlink`, `rename`, `mkdir`, `rmdir` and directories (step
// 21c; D399 to D405). rt.c includes this file, after file.c, whose
// handles and names it uses.
//
// **errno** (D405): a call here that fails sets perl's, and `$!` may then
// be read; one that works leaves both as they were, as perl does (T977).

static rt_value file_failed(rt_ctx *cx, rt_value gives) {
    cx->perl_errno = errno;
    cx->open_failed = 1;
    // (A number that underflowed before it shows no more, D151.)
    cx->underflowed = 0;
    return gives;
}

// ---- file tests (D400 to D402)

static int file_written(rt_ctx *cx, const struct stat *st) {
    for (rt_file *g = cx->files; g; g = g->next) {
        if (g->f != NULL && g->mode == FILE_WRITE && g->dev == st->st_dev && g->ino == st->st_ino) return 1;
    }
    return 0;
}

// And the file stdout is, when it is one: perl holds back what it prints
// there too, by a buffer of its own size (T986).
static int file_stdout(const struct stat *st) {
    struct stat out;
    return fstat(1, &out) == 0 && S_ISREG(out.st_mode) && out.st_dev == st->st_dev && out.st_ino == st->st_ino;
}

// The file asked of. With `size`, its size is wanted, which for a file
// the program has open for writing is perl's buffer's to say (D402): a
// handle nothing holds is closed by a collection first, as perl closed
// it when it was dropped, and the file asked of again.
static int file_ask(rt_ctx *cx, rt_value path, struct stat *st, int size) {
    char *name = file_name(cx, path);
    if (stat(name, st) != 0) {
        // perl warns, `Unsuccessful stat on filename containing newline`
        // (T987).
        size_t n = strlen(name);
        if (n > 0 && name[n - 1] == '\n') {
            int why = errno;
            rt_fault(cx, "a file test of a name that ends in a newline, of nothing that is there");
            errno = why;
        }
        return 0;
    }
    if (size && file_stdout(st)) rt_fault(cx, "the size of the file the program prints to");
    if (size && file_written(cx, st)) {
        rt_collect(cx);
        if (stat(name, st) != 0) return 0;
        if (file_written(cx, st)) rt_fault(cx, "the size of a file the program has open for writing");
    }
    // A handle the collection closed, now or before, and `close` did not
    // (step 21d, D413): perl may have the handle still.
    if (size && file_dropped(cx, st->st_dev, st->st_ino)) {
        rt_fault(cx, "the size of a file whose handle was dropped without close: perl may not have written it yet");
    }
    return 1;
}

rt_value rt_ft_e(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 0) ? rt_bool(1) : file_failed(cx, rt_undef());
}

rt_value rt_ft_f(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 0) ? rt_bool(S_ISREG(st.st_mode)) : file_failed(cx, rt_undef());
}

rt_value rt_ft_d(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 0) ? rt_bool(S_ISDIR(st.st_mode)) : file_failed(cx, rt_undef());
}

rt_value rt_ft_s(rt_ctx *cx, rt_value path) {
    struct stat st;
    if (!file_ask(cx, path, &st, 1)) return file_failed(cx, rt_undef());
    return rt_int((int64_t)st.st_size);
}

rt_value rt_ft_z(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 1) ? rt_bool(st.st_size == 0) : file_failed(cx, rt_undef());
}

// `-r -w -x` are perl's own reading of the mode (its `cando`), not the
// system's `access`: root reads and writes everything and runs what
// anyone may run, or a directory; the owner is held to the owner's bits,
// one of the file's group to the group's, anyone else to the rest.
static int file_may(const struct stat *st, mode_t bit) {
    uid_t uid = geteuid();
    if (uid == 0) return bit != S_IXUSR || (st->st_mode & 0111) != 0 || S_ISDIR(st->st_mode);
    if (st->st_uid == uid) return (st->st_mode & bit) != 0;
    int in = st->st_gid == getegid();
    if (!in) {
        int n = getgroups(0, NULL);
        gid_t *groups = n > 0 ? malloc((size_t)n * sizeof *groups) : NULL;
        if (groups != NULL) n = getgroups(n, groups);
        for (int k = 0; groups != NULL && k < n; k++) in |= groups[k] == st->st_gid;
        free(groups);
    }
    return (st->st_mode & (in ? bit >> 3 : bit >> 6)) != 0;
}

rt_value rt_ft_r(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 0) ? rt_bool(file_may(&st, S_IRUSR)) : file_failed(cx, rt_undef());
}

rt_value rt_ft_w(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 0) ? rt_bool(file_may(&st, S_IWUSR)) : file_failed(cx, rt_undef());
}

rt_value rt_ft_x(rt_ctx *cx, rt_value path) {
    struct stat st;
    return file_ask(cx, path, &st, 0) ? rt_bool(file_may(&st, S_IXUSR)) : file_failed(cx, rt_undef());
}

// ---- unlink, rename, mkdir, rmdir (D403)

// perl never unlinks a directory, whoever runs it: 0, and EISDIR.
rt_value rt_unlink(rt_ctx *cx, rt_value path) {
    char *name = file_name(cx, path);
    struct stat st;
    if (lstat(name, &st) != 0) return file_failed(cx, rt_int(0));
    if (S_ISDIR(st.st_mode)) {
        errno = EISDIR;
        return file_failed(cx, rt_int(0));
    }
    if (unlink(name) != 0) return file_failed(cx, rt_int(0));
    // Its last name: the file is no more (D413).
    if (st.st_nlink == 1) file_forgotten(cx, st.st_dev, st.st_ino);
    return rt_int(1);
}

rt_value rt_rename(rt_ctx *cx, rt_value from, rt_value to) {
    // Both looked at before either is used, and both in the one buffer.
    size_t first = file_name_at(cx, from, 0);
    file_name_at(cx, to, first);
    // What the new name was of, if it was a file's last name, is no more
    // once the rename has worked (D413).
    struct stat over;
    int had = lstat(cx->read_buf + first, &over) == 0 && S_ISREG(over.st_mode) && over.st_nlink == 1;
    struct stat from_st;
    int same = had && stat(cx->read_buf, &from_st) == 0 && from_st.st_dev == over.st_dev && from_st.st_ino == over.st_ino;
    if (rename(cx->read_buf, cx->read_buf + first) != 0) return file_failed(cx, rt_int(0));
    if (had && !same) file_forgotten(cx, over.st_dev, over.st_ino);
    return rt_int(1);
}

rt_value rt_mkdir(rt_ctx *cx, rt_value path) {
    return mkdir(file_name(cx, path), 0777) == 0 ? rt_int(1) : file_failed(cx, rt_int(0));
}

// perl takes `"0755"` for 755 and a mode below zero for every bit.
rt_value rt_mkdir_mode(rt_ctx *cx, rt_value path, rt_value mode) {
    if (mode.tag == RT_TAG_UNDEF) rt_fault(cx, "undef where a number is wanted");
    if (mode.tag != RT_TAG_INT || mode.as.i < 0 || mode.as.i > 07777) rt_fault(cx, "mkdir's mode is not a whole number from 0 to 07777");
    return mkdir(file_name(cx, path), (mode_t)mode.as.i) == 0 ? rt_int(1) : file_failed(cx, rt_int(0));
}

rt_value rt_rmdir(rt_ctx *cx, rt_value path) {
    return rmdir(file_name(cx, path)) == 0 ? rt_int(1) : file_failed(cx, rt_int(0));
}

// ---- directories (D404)

// perl closes the directory the handle had open first, whether or not
// the new one opens.
rt_value rt_opendir(rt_ctx *cx, rt_value handle, rt_value path) {
    rt_file *f = file_of(cx, handle);
    if (f->f != NULL) rt_fault(cx, "opendir of a file handle whose file is open");
    char *name = file_name(cx, path);
    if (f->d != NULL) closedir(f->d);
    f->d = opendir(name);
    if (f->d == NULL && (errno == EMFILE || errno == ENFILE)) {
        // Too many files open: the ones nothing holds are closed.
        rt_collect(cx);
        f->d = opendir(name);
    }
    return f->d != NULL ? rt_int(1) : file_failed(cx, rt_undef());
}

static rt_file *dir_of(rt_ctx *cx, rt_value handle, const char *what) {
    rt_file *f = file_of(cx, handle);
    if (f->d == NULL) {
        char said[96];
        snprintf(said, sizeof said, "%s of a file handle with no directory open", what);
        rt_fault(cx, said);
    }
    return f;
}

// The next name, in the system's order, `.` and `..` among them; undef
// at the end. Its bytes are characters (D280).
rt_value rt_readdir(rt_ctx *cx, rt_value handle) {
    rt_file *f = dir_of(cx, handle, "readdir");
    struct dirent *e = readdir(f->d);
    if (e == NULL) return rt_undef();
    return bytes_as_characters(cx, e->d_name, strlen(e->d_name));
}

void rt_list_add_names(rt_ctx *cx, rt_value list, rt_value handle) {
    for (;;) {
        rt_value name = rt_readdir(cx, handle);
        if (name.tag == RT_TAG_UNDEF) return;
        rt_list_add(cx, list, name);
    }
}

rt_value rt_closedir(rt_ctx *cx, rt_value handle) {
    rt_file *f = dir_of(cx, handle, "closedir");
    closedir(f->d);
    f->d = NULL;
    return rt_int(1);
}
