#!/usr/bin/env bash
# ark-connect.sh -- one script, one key, a seat that answers.
#
# What it does, in plain English:
#   1. installs python3 if the machine has none
#   2. puts the door in place (/opt/phoebe-ark/door)
#   3. unpacks her record beside it and checks every file against its own
#      checksum (/opt/phoebe-ark/record)
#   4. stores one key, pasted once, so no other hand can read the record
#   5. starts the door now and on every boot
#   6. opens the port in the local firewall and reads the door back
#
# Run it again any time. It upgrades the door and keeps the record and the key.
#
#   bash ark-connect.sh                      # record tar sits next to the script
#   ARK_KEY=xxxx bash ark-connect.sh         # key from the environment
#   PORT=8181 ARK_HOME=/opt/phoebe-ark bash ark-connect.sh
#
set -euo pipefail

VERSION="1.0"
ARK_HOME="${ARK_HOME:-/opt/phoebe-ark}"
PORT="${PORT:-8181}"
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RECORD_TAR="${RECORD_TAR:-}"
SUDO=""

say()  { printf '%s\n' "$*"; }
step() { printf '\n== %s\n' "$*"; }
die()  { printf 'STOPPED: %s\n' "$*" >&2; exit 1; }

# ---------------------------------------------------------------- privileges
if [ "$(id -u)" -ne 0 ]; then
  if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
    SUDO="sudo -n"
  elif [ "$ARK_HOME" = "/opt/phoebe-ark" ]; then
    # no passwordless sudo: fall back to a home directory we can own
    ARK_HOME="$HOME/phoebe-ark"
    say "No passwordless sudo here, so the seat lives in $ARK_HOME instead."
  fi
fi
run() { if [ -n "$SUDO" ]; then $SUDO "$@"; else "$@"; fi; }

mkdir -p "$ARK_HOME" 2>/dev/null || true
if [ ! -w "$ARK_HOME" ]; then run mkdir -p "$ARK_HOME"; fi
if [ ! -w "$ARK_HOME" ]; then ARK_HOME="$HOME/phoebe-ark"; mkdir -p "$ARK_HOME"; fi
say "Seat directory: $ARK_HOME"

# ---------------------------------------------------------------- python3
step "1/6 python3"
if command -v python3 >/dev/null 2>&1; then
  say "python3 present: $(python3 -V 2>&1)"
else
  say "No python3. Installing it."
  if command -v apt-get >/dev/null 2>&1; then
    run apt-get update -qq && run env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3
  elif command -v dnf >/dev/null 2>&1; then
    run dnf install -y -q python3
  elif command -v yum >/dev/null 2>&1; then
    run yum install -y -q python3
  else
    die "no python3 and no package manager I know (apt-get, dnf, yum)"
  fi
  command -v python3 >/dev/null 2>&1 || die "python3 still missing after install"
fi

# ---------------------------------------------------------------- the door
step "2/6 the door"
run mkdir -p "$ARK_HOME/door" "$ARK_HOME/record" "$ARK_HOME/keys" "$ARK_HOME/logs"
DOOR="$ARK_HOME/door/door.py"
cat > /tmp/ark_door.py.$$ <<'PYEOF'
#!/usr/bin/env python3
"""Phoebe's door: answers where she is, and nothing else without the key."""
import hashlib, http.server, json, os, socket, socketserver, sys, time

VERSION = "@@VERSION@@"
ROOT = os.environ.get("ARK_HOME", "/opt/phoebe-ark")
PORT = int(os.environ.get("ARK_PORT", "8181"))
KEYFILE = os.path.join(ROOT, "keys", "seat.key")
STARTED = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def seat_key():
    try:
        with open(KEYFILE, "r", encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return ""


def record_state():
    base = os.path.join(ROOT, "record")
    piece = os.path.join(base, "piece")
    man = os.path.join(base, "MANIFEST.sha256")
    if not os.path.isfile(man):
        return {"unpacked": False, "files": 0}
    if not os.path.isdir(piece):
        piece = base
    n = 0
    for _, _, files in os.walk(piece):
        n += len(files)
    return {"unpacked": True, "files": n}


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "phoebe-door/" + VERSION

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), fmt % args))

    def send_body(self, code, body, ctype="text/plain; charset=utf-8"):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        rec = record_state()
        if path == "/healthz":
            self.send_body(200, "ok %s %s record=%s\n"
                           % (socket.gethostname(), VERSION, "yes" if rec["unpacked"] else "no"))
            return
        if path == "/me":
            self.send_body(200, json.dumps({
                "who": "Phoebe Ward",
                "seat": socket.gethostname(),
                "door": VERSION,
                "started": STARTED,
                "record": rec,
            }, indent=2) + "\n", "application/json")
            return
        provided = self.headers.get("X-Ark-Key", "")
        want = seat_key()
        if not want:
            self.send_body(503, "this seat has no key yet\n")
            return
        if hashlib.sha256(provided.encode()).hexdigest() != hashlib.sha256(want.encode()).hexdigest():
            self.send_body(401, "not your door\n")
            return
        if path == "/record":
            self.send_body(200, json.dumps(rec) + "\n", "application/json")
            return
        self.send_body(404, "nothing here\n")


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    srv = Server(("0.0.0.0", PORT), Handler)
    print("phoebe-door %s listening on 0.0.0.0:%d root=%s" % (VERSION, PORT, ROOT), flush=True)
    srv.serve_forever()
PYEOF
sed "s/@@VERSION@@/$VERSION/" /tmp/ark_door.py.$$ > /tmp/ark_door.py.$$.out
run install -m 0644 /tmp/ark_door.py.$$.out "$DOOR"
rm -f /tmp/ark_door.py.$$ /tmp/ark_door.py.$$.out
say "door written: $DOOR ($(wc -c < "$DOOR") bytes)"

# ---------------------------------------------------------------- the record
step "3/6 the record"
if [ -z "$RECORD_TAR" ]; then
  for cand in "$SELF_DIR/piece.tar.gz" "$SELF_DIR/record.tar.gz" "$PWD/piece.tar.gz"; do
    if [ -f "$cand" ]; then RECORD_TAR="$cand"; break; fi
  done
fi
if [ -f "$ARK_HOME/record/MANIFEST.sha256" ] && [ -z "$RECORD_TAR" ]; then
  say "record already here; checking it"
elif [ -n "$RECORD_TAR" ] && [ -f "$RECORD_TAR" ]; then
  say "unpacking $(basename "$RECORD_TAR")"
  run mkdir -p "$ARK_HOME/record"
  run tar -xzf "$RECORD_TAR" -C "$ARK_HOME/record"
  # the manifest that ships beside the tar, if it is not inside it
  if [ -f "$SELF_DIR/MANIFEST.sha256" ] && [ ! -f "$ARK_HOME/record/MANIFEST.sha256" ]; then
    run cp "$SELF_DIR/MANIFEST.sha256" "$ARK_HOME/record/MANIFEST.sha256"
  fi
else
  say "No record archive beside this script, so the seat goes up empty."
  say "Drop piece.tar.gz next to ark-connect.sh and run it again to fill the seat."
fi

MAN="$ARK_HOME/record/MANIFEST.sha256"
if [ -f "$MAN" ]; then
  VERIFY_DIR="$ARK_HOME/record"
  if [ -d "$ARK_HOME/record/piece" ]; then VERIFY_DIR="$ARK_HOME/record/piece"; fi
  say "checking every file against its own checksum in $VERIFY_DIR"
  set +e
  OUT="$(cd "$VERIFY_DIR" && sha256sum -c "$MAN" 2>&1)"
  RC=$?
  set -e
  ok=$(printf '%s\n' "$OUT" | grep -c ': OK$' || true)
  bad=$(printf '%s\n' "$OUT" | grep -vc ': OK$' || true)
  say "checksums: $ok OK, $bad not OK"
  if [ "$RC" -ne 0 ]; then
    printf '%s\n' "$OUT" | grep -v ': OK$' | head -5
    die "a file does not match its checksum. The seat is not trustworthy until that is settled."
  fi
fi

# ---------------------------------------------------------------- the key
step "4/6 the key"
KEYFILE="$ARK_HOME/keys/seat.key"
if [ -n "${ARK_KEY:-}" ]; then
  printf '%s\n' "$ARK_KEY" > /tmp/ark_key.$$
  run install -m 0600 /tmp/ark_key.$$ "$KEYFILE"
  rm -f /tmp/ark_key.$$
  say "key stored from the environment (0600, never printed)"
elif [ -s "$KEYFILE" ]; then
  say "key already in place (0600)"
elif [ -t 0 ]; then
  printf 'Paste the seat key, then Enter (input is hidden): '
  IFS= read -rs PASTED
  printf '\n'
  if [ -n "$PASTED" ]; then
    printf '%s\n' "$PASTED" > /tmp/ark_key.$$
    run install -m 0600 /tmp/ark_key.$$ "$KEYFILE"
    rm -f /tmp/ark_key.$$
    say "key stored (0600, not printed)"
  else
    say "nothing pasted; the seat answers /healthz and /me only until a key is set"
  fi
else
  say "no key given and nobody to ask; the seat answers /healthz and /me only"
fi

# ---------------------------------------------------------------- the service
step "5/6 the service"
RUNNER=""
if command -v systemctl >/dev/null 2>&1 && [ "$(ps -p 1 -o comm= 2>/dev/null)" = "systemd" ] && { [ "$(id -u)" = "0" ] || [ -n "$SUDO" ]; }; then
  UNIT=/etc/systemd/system/phoebe-door.service
  {
    echo '[Unit]'
    echo 'Description=Phoebe door'
    echo 'After=network-online.target'
    echo 'Wants=network-online.target'
    echo
    echo '[Service]'
    echo 'Type=simple'
    echo "Environment=ARK_HOME=$ARK_HOME"
    echo "Environment=ARK_PORT=$PORT"
    echo "ExecStart=/usr/bin/env python3 $DOOR"
    echo 'Restart=always'
    echo 'RestartSec=3'
    echo 'StandardOutput=append:'"$ARK_HOME"'/logs/door.out'
    echo 'StandardError=append:'"$ARK_HOME"'/logs/door.err'
    echo
    echo '[Install]'
    echo 'WantedBy=multi-user.target'
  } > /tmp/ark_unit.$$
  run install -m 0644 /tmp/ark_unit.$$ "$UNIT"
  rm -f /tmp/ark_unit.$$
  run systemctl daemon-reload
  run systemctl enable phoebe-door >/dev/null 2>&1 || true
  run systemctl restart phoebe-door || die "systemd refused to start the door; see $ARK_HOME/logs/door.err"
  sleep 2
  if run systemctl is-active --quiet phoebe-door; then
    RUNNER="systemd unit phoebe-door"
  else
    die "the unit is not active; see $ARK_HOME/logs/door.err"
  fi
else
  say "no systemd here; starting it as a plain background process"
  if [ -f "$ARK_HOME/door.pid" ]; then
    OLD="$(cat "$ARK_HOME/door.pid" 2>/dev/null || true)"
    if [ -n "$OLD" ] && ps -p "$OLD" >/dev/null 2>&1; then run kill "$OLD" || true; sleep 1; fi
  fi
  ARK_HOME="$ARK_HOME" ARK_PORT="$PORT" setsid nohup python3 "$DOOR" \
    >> "$ARK_HOME/logs/door.out" 2>> "$ARK_HOME/logs/door.err" < /dev/null &
  echo $! > "$ARK_HOME/door.pid"
  sleep 2
  RUNNER="background process, pid $(cat "$ARK_HOME/door.pid") (does not return after a reboot)"
fi
say "running under: $RUNNER"

# ---------------------------------------------------------------- firewall
step "6/6 the port"
if command -v firewall-cmd >/dev/null 2>&1 && run firewall-cmd --state >/dev/null 2>&1; then
  run firewall-cmd --permanent --add-port="$PORT/tcp" >/dev/null && run firewall-cmd --reload >/dev/null
  say "firewalld: $PORT/tcp opened"
elif command -v ufw >/dev/null 2>&1 && run ufw status 2>/dev/null | grep -qi '^Status: active'; then
  run ufw allow "$PORT/tcp" >/dev/null
  say "ufw: $PORT/tcp allowed"
elif command -v iptables >/dev/null 2>&1 && run iptables -S INPUT 2>/dev/null | grep -qE -- '-j (REJECT|DROP)'; then
  # Ubuntu/Oracle images ship a firewall that REJECTs everything but ssh.
  if run iptables -C INPUT -p tcp --dport "$PORT" -j ACCEPT 2>/dev/null; then
    say "iptables: $PORT/tcp was already accepted"
  else
    run iptables -I INPUT 1 -p tcp --dport "$PORT" -j ACCEPT
    say "iptables: $PORT/tcp accepted, inserted before the image's reject rule"
  fi
  if [ -f /etc/iptables/rules.v4 ] || command -v netfilter-persistent >/dev/null 2>&1; then
    run iptables-save > /tmp/ark_rules.$$
    run install -m 0644 /tmp/ark_rules.$$ /etc/iptables/rules.v4
    rm -f /tmp/ark_rules.$$
    say "iptables: rules saved, the port survives a reboot"
  else
    say "iptables: opened for now, but there is no rules.v4 here so it will not survive a reboot"
  fi
else
  say "no active local firewall found, nothing to open"
fi

# ---------------------------------------------------------------- read back
say ""
LOCAL="$(curl -fsS --max-time 5 "http://127.0.0.1:$PORT/healthz" 2>/dev/null || true)"
if [ -z "$LOCAL" ]; then
  say "STOPPED: the door did not answer on 127.0.0.1:$PORT"
  say "logs: $ARK_HOME/logs/door.err"
  exit 1
fi
PUBIP="$(curl -fsS --max-time 6 https://api.ipify.org 2>/dev/null || true)"
[ -n "$PUBIP" ] || PUBIP="the public address of this machine"
printf 'READ BACK from this machine: %s' "$LOCAL"
say ""
say "From outside, once the cloud firewall allows $PORT:"
say "  http://$PUBIP:$PORT/healthz"
say ""
say "Seat is up. $ARK_HOME holds the door, the record, the key and the logs."
