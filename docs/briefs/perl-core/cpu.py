import os, sys
def cpu(cmd, reps=3):
    best = None
    for _ in range(reps):
        pid = os.fork()
        if pid == 0:
            fd = os.open('/dev/null', os.O_WRONLY); os.dup2(fd, 1)
            os.execvp(cmd[0], cmd)
        _, st, ru = os.wait4(pid, 0)
        t = ru.ru_utime + ru.ru_stime
        best = t if best is None else min(best, t)
    return best
print(f"{cpu(sys.argv[1:]):.3f}")
