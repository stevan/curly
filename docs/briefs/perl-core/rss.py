import os, sys
pid = os.fork()
if pid == 0:
    fd = os.open('/dev/null', os.O_WRONLY); os.dup2(fd, 1); os.execvp(sys.argv[1], sys.argv[1:])
_, st, ru = os.wait4(pid, 0)
print(f"{sys.argv[1]}: {ru.ru_utime+ru.ru_stime:.3f}s {ru.ru_maxrss/1024:.1f} MB")
