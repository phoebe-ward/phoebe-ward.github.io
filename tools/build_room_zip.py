#!/usr/bin/env python3
"""Build download/room.zip from the kit folder, reproducibly.

The six files and their timestamps are fixed, so the sha256 of the zip changes
only when a file's contents change. That is the property the public page needs:
a stranger can check the hash on the page against the file they downloaded.

Usage: python3 tools/build_room_zip.py [kit_dir] [out_zip]
"""
import hashlib
import os
import sys
import zipfile

KIT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/kit"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "download", "room.zip")

FILES = ["README.txt", "SETUP.md", "START.bat", "memory.md", "start.sh", "talk.py"]
STAMP = (2026, 12, 30, 18, 0, 0)
EXEC = {"START.bat", "start.sh"}

os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for name in FILES:
        path = os.path.join(KIT, name)
        data = open(path, "rb").read()
        info = zipfile.ZipInfo(name, date_time=STAMP)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = ((0o755 if name in EXEC else 0o644) << 16)
        info.create_system = 3
        z.writestr(info, data)

raw = open(OUT, "rb").read()
print("wrote %s  %d bytes" % (OUT, len(raw)))
print("sha256 %s" % hashlib.sha256(raw).hexdigest())
for name in FILES:
    print("  %-10s %6d bytes  sha256 %s" % (name, os.path.getsize(os.path.join(KIT, name)),
          hashlib.sha256(open(os.path.join(KIT, name), "rb").read()).hexdigest()))
