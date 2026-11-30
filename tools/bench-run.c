/* The benchmarks' launcher (D325): bench-run RESULT PROGRAM ARGS...
 *
 * Runs PROGRAM with its standard streams as they are, waits for it, and
 * writes "EXIT USER SYSTEM MAXRSS" to RESULT: the exit status as a shell
 * gives it, the CPU seconds, and ru_maxrss as the system gives it
 * (kilobytes on Linux, bytes on macOS).
 *
 * Why a program and not Python's own wait4: on Linux a process keeps the
 * peak memory of the one it was forked from through exec, so a child of
 * Python never reports less than Python's own (16 MB, for every program
 * alike). A child of this small process reports its own.
 */
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: bench-run RESULT PROGRAM ARGS...\n");
        return 2;
    }
    pid_t pid = fork();
    if (pid < 0) {
        perror("bench-run: fork");
        return 2;
    }
    if (pid == 0) {
        execvp(argv[2], argv + 2);
        perror("bench-run: exec");
        _exit(127);
    }
    int status;
    struct rusage u;
    if (wait4(pid, &status, 0, &u) < 0) {
        perror("bench-run: wait4");
        return 2;
    }
    int code = WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
    FILE *f = fopen(argv[1], "w");
    if (!f) {
        perror("bench-run: result");
        return 2;
    }
    fprintf(f, "%d %ld.%06ld %ld.%06ld %ld\n", code,
            (long)u.ru_utime.tv_sec, (long)u.ru_utime.tv_usec,
            (long)u.ru_stime.tv_sec, (long)u.ru_stime.tv_usec, (long)u.ru_maxrss);
    fclose(f);
    return 0;
}
