# probe.py OUT : run as the test command under Akatheon Turbo on a GitHub runner. Walks this process's ancestors and
# records, for each, whether the names of the secrets Turbo was given appear in its environment as it was exec'd
# (/proc/<pid>/environ). It writes names and process names only, never a value.
import os, sys
NAMES = ("AKCI_LICENSE_KEY", "AKCI_SIGNING_KEY", "AKCI_GITHUB_TOKEN", "AKATHEON_CI_TOKEN")
pid, rows, found = os.getpid(), [], []
while pid > 1:
    try:
        env = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
        comm = open(f"/proc/{pid}/comm").read().strip()
        stat = open(f"/proc/{pid}/stat").read()
    except OSError as e:
        rows.append(f"{pid}: unreadable ({e.__class__.__name__})")
        break
    keys = {e.split(b"=", 1)[0].decode(errors="replace") for e in env if b"=" in e}
    hit = sorted(n for n in NAMES if n in keys)
    rows.append(f"{pid} {comm}: {', '.join(hit) if hit else 'none'}")
    found += hit
    pid = int(stat.rsplit(")", 1)[1].split()[1])
open(sys.argv[1], "w").write(("FOUND " + " ".join(sorted(set(found))) if found else "NONE") + "\n" + "\n".join(rows) + "\n")
