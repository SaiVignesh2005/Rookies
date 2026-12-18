#!/usr/bin/env python3
# usage: python maze_explorer.py HOST PORT
# Depth-first explorer for the w/a/s/d labyrinth. Keeps one live connection, backtracks with the
# reverse move, and after a death reconnects and replays the safe path. Walls and deadly moves are
# remembered in maze_state.json so a re-run never repeats them. Everything is logged to maze_log.txt.
# Stops on the first response it does not recognise, so you can read it.
import socket, re, sys, json, time

HOST, PORT = sys.argv[1], int(sys.argv[2])
VEC = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}
REV = {"w": "s", "s": "w", "a": "d", "d": "a"}
STATE, LOG = "maze_state.json", "maze_log.txt"
FLAG_RE = re.compile(r"Shaastra\{[^}]*\}", re.I)
EXITS_RE = re.compile(r"\(exits:\s*(\d+)\)")
PROMPT = "Move> "
sys.setrecursionlimit(20000)
sys.stdout.reconfigure(errors="replace")

logf = open(LOG, "a", encoding="utf-8")
def log(*a):
    logf.write(" ".join(str(x) for x in a) + "\n")
    logf.flush()

try:
    st = json.load(open(STATE))
except Exception:
    st = {"walls": [], "dead": []}
walls = {tuple(x) for x in st["walls"]}   # (x, y, dir)
dead = {tuple(x) for x in st["dead"]}     # (x, y, dir)
def save():
    json.dump({"walls": sorted(walls), "dead": sorted(dead)}, open(STATE, "w"))

class Conn:
    def __init__(self):
        self.s = socket.create_connection((HOST, PORT), timeout=10)
        self.closed = False
        self.banner = self.read(first=5.0)
        log("BANNER", repr(self.banner))
    def read(self, first=4.0, quiet=0.7):
        buf = b""
        self.s.settimeout(first)
        try:
            while True:
                c = self.s.recv(4096)
                if not c:
                    self.closed = True
                    break
                buf += c
                if buf.endswith(PROMPT.encode()):
                    break
                self.s.settimeout(quiet)
        except socket.timeout:
            pass
        except OSError:
            self.closed = True
        return buf.decode("utf-8", "replace")
    def move(self, d):
        try:
            self.s.sendall(d.encode() + b"\n")
        except OSError:
            self.closed = True
            return ""
        txt = self.read()
        log("MOVE", d, repr(txt), "CLOSED" if self.closed else "")
        return txt

def classify(txt, closed):
    if FLAG_RE.search(txt):
        return "flag", None
    if "Blocked by a wall" in txt:
        return "wall", None
    m = EXITS_RE.search(txt)
    if m and not closed:
        return "moved", int(m.group(1))
    if closed:
        return "dead", None
    return "unknown", None

def finish_flag(txt):
    print("\n*** FLAG TEXT RECEIVED ***")
    print(txt)
    open("maze_flag.txt", "w", encoding="utf-8").write(txt)
    save()
    sys.exit(0)

def stop_unknown(txt, path):
    print("\n*** UNRECOGNISED RESPONSE - stopping. Paste this to your assistant: ***")
    print("path from start:", "".join(path))
    print("raw:", repr(txt))
    save()
    sys.exit(2)

class Session:
    def __init__(self):
        self.path = []
        self.pos = (0, 0)
        self.seen_death = set()
        self.conn = Conn()
        self.start_exits = int(EXITS_RE.search(self.conn.banner).group(1))
    def reconnect(self):
        self.conn = Conn()
        for m in self.path:
            txt = self.conn.move(m)
            kind, _ = classify(txt, self.conn.closed)
            if kind == "flag":
                finish_flag(txt)
            if kind != "moved":
                raise RuntimeError("replay diverged at move %s: %r" % (m, txt))
            time.sleep(0.05)
    def step(self, d):
        txt = self.conn.move(d)
        kind, info = classify(txt, self.conn.closed)
        time.sleep(0.05)
        if kind == "flag":
            finish_flag(txt)
        if kind == "unknown":
            stop_unknown(txt, self.path + [d])
        if kind == "dead":
            msg = txt.strip()
            if msg not in self.seen_death:
                self.seen_death.add(msg)
                print("  DEATH message (new):", repr(msg))
            self.reconnect()
        if kind == "moved":
            self.path.append(d)
            self.pos = (self.pos[0] + VEC[d][0], self.pos[1] + VEC[d][1])
        return kind, info
    def back(self, d, expect_exits):
        txt = self.conn.move(REV[d])
        kind, info = classify(txt, self.conn.closed)
        time.sleep(0.05)
        if kind == "flag":
            finish_flag(txt)
        if kind == "unknown":
            stop_unknown(txt, self.path + [REV[d]])
        self.path.pop()
        self.pos = (self.pos[0] - VEC[d][0], self.pos[1] - VEC[d][1])
        if not (kind == "moved" and info == expect_exits):
            print("  resync: backtrack gave %s (exits=%s, expected %s)" % (kind, info, expect_exits))
            self.reconnect()

S = Session()
rooms = {(0, 0): S.start_exits}
visited = {(0, 0)}
print("start: exits =", S.start_exits)

def dfs(pos, arrived_by):
    for d in "wasd":
        if arrived_by and d == REV[arrived_by]:
            continue
        key = (pos[0], pos[1], d)
        if key in walls or key in dead:
            continue
        npos = (pos[0] + VEC[d][0], pos[1] + VEC[d][1])
        if npos in visited:
            continue
        kind, info = S.step(d)
        if kind == "wall":
            walls.add(key)
            save()
            continue
        if kind == "dead":
            dead.add(key)
            save()
            print("  dead move: from", pos, d, "(known deadly:", len(dead), ")")
            continue
        visited.add(npos)
        rooms[npos] = info
        print("  %s -> %s exits=%s depth=%d" % (d, npos, info, len(S.path)))
        dfs(npos, d)
        S.back(d, rooms[pos])

dfs((0, 0), None)
print("\nSearch finished with no flag text seen.")
print("rooms:", len(rooms), "walls:", len(walls), "deadly moves:", len(dead))
save()
