"""gpu_lock.py - one Blender GPU job at a time across parallel agents.
CLI:  python -E gpu_lock.py run <name> -- <command...>   waits for the lock, runs command, releases (also on error)
      python -E gpu_lock.py status                        shows who holds it
Lock file: tools\\gpu.lock (holder name + pid + time). A lock older than 3 h with a dead pid is stolen."""
import os, subprocess, sys, time
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gpu.lock")

def alive(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
        return str(pid) in out
    except Exception:
        return True

def acquire(name):
    while True:
        try:
            fd = os.open(L, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{name}|{os.getpid()}|{time.time()}".encode()); os.close(fd); return
        except FileExistsError:
            try:
                n, pid, t = open(L).read().split("|")
                if time.time() - float(t) > 10800 and not alive(int(pid)):
                    os.remove(L); continue
            except Exception:
                pass
            time.sleep(15)

def release():
    try: os.remove(L)
    except FileNotFoundError: pass

if __name__ == "__main__":
    if sys.argv[1] == "status":
        print(open(L).read() if os.path.exists(L) else "free")
    elif sys.argv[1] == "run":
        i = sys.argv.index("--")
        acquire(sys.argv[2])
        try:
            sys.exit(subprocess.run(sys.argv[i + 1:]).returncode)
        finally:
            release()
